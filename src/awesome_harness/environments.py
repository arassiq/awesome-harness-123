"""Per-verification Docker Compose environments with explicit phase evidence."""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path
from typing import Any


def validate_environment(value: object) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != {"compose_file", "wait_seconds"}:
        raise ValueError("environment requires compose_file and explicit wait_seconds")
    path = value["compose_file"]
    if (
        not isinstance(path, str)
        or not path
        or Path(path).is_absolute()
        or ".." in Path(path).parts
    ):
        raise ValueError("compose_file must be a repository-relative path")
    if type(value["wait_seconds"]) is not int or value["wait_seconds"] <= 0:
        raise ValueError("wait_seconds must be a positive, profile-chosen readiness timeout")
    return value


class ComposeEnvironment:
    """Never attach to or clean up an existing/shared project."""

    def __init__(self, snapshot: Path, artifacts: Path, run_id: str, profile: dict[str, Any]):
        self.profile = validate_environment(profile)
        self.project = "harness-" + run_id
        self.compose_file = (snapshot / profile["compose_file"]).resolve()
        if (
            not self.compose_file.is_relative_to(snapshot.resolve())
            or not self.compose_file.is_file()
        ):
            raise ValueError("compose_file must exist within the captured source")
        self.command = [
            "docker",
            "compose",
            "--project-name",
            self.project,
            "--file",
            str(self.compose_file),
        ]
        self.artifacts = artifacts
        self.phases: dict[str, Any] = {"project": self.project}

    def run(self, phase: str, args: list[str]) -> int:
        with (
            (self.artifacts / f"{phase}.stdout.log").open("wb") as out,
            (self.artifacts / f"{phase}.stderr.log").open("wb") as err,
        ):
            code = subprocess.run(
                self.command + args, stdout=out, stderr=err, check=False
            ).returncode
        self.phases[phase] = {"exit_code": code}
        return code

    def preflight(self) -> None:
        if self.run("config", ["config", "--format", "json"]):
            raise ValueError("invalid compose configuration; inspect config artifacts")
        config = json.loads((self.artifacts / "config.stdout.log").read_text())
        if not config.get("services"):
            raise ValueError("verification profile must define services")
        for service in config.get("services", {}).values():
            if (
                service.get("container_name")
                or service.get("ports")
                or service.get("privileged")
                or service.get("network_mode")
                or service.get("devices")
                or service.get("volumes")
                or service.get("external_links")
                or service.get("pid")
                or service.get("ipc") == "host"
            ):
                raise ValueError(
                    "isolated profile forbids fixed names/ports, mounts and host access"
                )
            health = service.get("healthcheck", {})
            if not health.get("test") or health.get("disable"):
                raise ValueError("each verification service requires an explicit healthcheck")
            if not service.get("image") or service.get("build"):
                raise ValueError(
                    "verification services require versioned images; builds unsupported"
                )
            reference = service["image"].rsplit("/", 1)[-1]
            if ":" not in reference or reference.endswith(":latest"):
                raise ValueError("use an explicit image version or digest, not latest")
        for kind in ("networks", "volumes", "configs", "secrets"):
            for definition in config.get(kind, {}).values():
                if definition.get("external"):
                    raise ValueError("external shared resources are not supported")
                name = definition.get("name")
                if name and not name.startswith(self.project + "_"):
                    raise ValueError("resource names must belong to this generated project")
                if kind in {"configs", "secrets"}:
                    raise ValueError(
                        "compose config/secret mounts are unsupported in isolated profile"
                    )
        self.phases["validated"] = True

    def start(self) -> bool:
        return (
            self.run(
                "setup", ["up", "-d", "--wait", "--wait-timeout", str(self.profile["wait_seconds"])]
            )
            == 0
        )

    def environment(self) -> dict[str, str]:
        return dict(
            os.environ,
            HARNESS_COMPOSE_PROJECT=self.project,
            HARNESS_COMPOSE_FILE=str(self.compose_file),
        )

    def finish(self) -> bool:
        for phase, args in (
            ("services", ["ps", "--all", "--format", "json"]),
            ("images", ["images", "--format", "json"]),
            ("service-logs", ["logs", "--no-color"]),
        ):
            try:
                self.run(phase, args)
            except OSError as error:
                self.phases[phase] = {"error": str(error)[:300]}
        # Only resources belonging to this generated verification project are removed.
        try:
            return self.run("cleanup", ["down", "--volumes", "--remove-orphans"]) == 0
        except OSError as error:
            self.phases["cleanup"] = {"error": str(error)[:300]}
            return False
