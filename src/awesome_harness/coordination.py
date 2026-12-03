"""Local coordination operations shared by CLI and future API callers.

Worker statements are untrusted reports. Process results and source identities
are recorded separately; passing verification never automatically accepts work.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import sqlite3
import subprocess
import tempfile
import uuid
import xml.etree.ElementTree as ET
from collections.abc import Sequence
from datetime import UTC, datetime
from fnmatch import fnmatchcase
from pathlib import Path
from typing import Any

from awesome_harness.environments import ComposeEnvironment, validate_environment
from awesome_harness.reports import read_report
from awesome_harness.runtime_observation import permission_observation
from awesome_harness.usage import opencode_usage
from awesome_harness.workspaces import provision, snapshot


class CoordinationError(ValueError):
    """An operation cannot safely proceed in the recorded state."""


def _id() -> str:
    return uuid.uuid4().hex


def _encode(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _digest(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def _files(root: Path) -> dict[str, bytes]:
    result = subprocess.run(
        ["git", "-C", str(root), "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
        capture_output=True,
        check=False,
    )
    if result.returncode:
        raise CoordinationError("target must be a Git repository")
    output: dict[str, bytes] = {}
    for name in sorted(set(result.stdout.decode().split("\0")) - {""}):
        relative = Path(name)
        if relative.is_absolute() or ".." in relative.parts:
            raise CoordinationError("invalid repository path")
        if relative.parts[0] in {".git", ".harness"}:
            continue
        source = root / relative
        if source.is_symlink() or not source.resolve().is_relative_to(root):
            raise CoordinationError(f"snapshot does not support symlinks: {name}")
        if source.is_file():
            output[name] = source.read_bytes()
    return output


def _identity(files: dict[str, bytes]) -> str:
    return _digest(_encode({name: _digest(data) for name, data in files.items()}).encode())


def validate_order(value: object) -> dict[str, Any]:
    """Validate the small v1 work-order contract without provider dependencies."""
    fields = {"schema_version", "objective", "scope", "constraints", "acceptance", "verify"}
    if (
        not isinstance(value, dict)
        or not fields.issubset(value)
        or set(value) - fields - {"environment"}
        or value["schema_version"] != 1
    ):
        raise CoordinationError(f"work order requires exactly {sorted(fields)}; version must be 1")
    if type(value["schema_version"]) is not int:
        raise CoordinationError("schema_version must be an integer")
    if "environment" in value:
        validate_environment(value["environment"])
    for key in ("objective",):
        if not isinstance(value[key], str) or not value[key].strip():
            raise CoordinationError(f"{key} must be a nonempty string")
    for key in ("scope", "constraints", "acceptance", "verify"):
        items = value[key]
        if not isinstance(items, list) or not items:
            raise CoordinationError(f"{key} must be a nonempty string array")
        if not all(isinstance(item, str) and item.strip() for item in items):
            raise CoordinationError(f"{key} must contain nonempty strings")
    if len(_encode(value).encode()) > 16384:
        raise CoordinationError("work order exceeds provisional 16 KiB input bound")
    return value


def validate_report(value: object) -> dict[str, Any]:
    """Reports remain semantic claims, even after structural validation."""
    fields = {"action", "state", "result", "unresolved", "evidence"}
    if not isinstance(value, dict) or set(value) != fields:
        raise CoordinationError(f"worker report requires exactly {sorted(fields)}")
    for key in ("action", "state", "result"):
        if not isinstance(value[key], str) or not value[key].strip():
            raise CoordinationError(f"{key} must be a nonempty string")
    for key in ("unresolved", "evidence"):
        if not isinstance(value[key], list) or not all(
            isinstance(item, str) and item.strip() for item in value[key]
        ):
            raise CoordinationError(f"{key} must be a string array")
    if len(_encode(value).encode()) > 4096:
        raise CoordinationError("worker report exceeds provisional 4096-byte bound")
    return value


class Coordinator:
    """Single-host SQLite ledger with explicit operations and atomic state updates."""

    def __init__(self, store: Path):
        self.store = store.resolve()
        self.store.mkdir(parents=True, exist_ok=True)
        self.db = self.store / "ledger.sqlite3"
        with self._connect() as connection:
            connection.execute(
                "CREATE TABLE IF NOT EXISTS tasks (id TEXT PRIMARY KEY, data TEXT NOT NULL)"
            )
            connection.execute(
                "CREATE TABLE IF NOT EXISTS events "
                "(sequence INTEGER PRIMARY KEY AUTOINCREMENT, task_id TEXT, data TEXT NOT NULL)"
            )

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db)

    def _record(self, task: dict[str, Any], event: str) -> None:
        with self._connect() as connection:
            connection.execute("BEGIN IMMEDIATE")
            row = connection.execute("SELECT data FROM tasks WHERE id=?", (task["id"],)).fetchone()
            previous = json.loads(row[0]) if row else None
            if previous and previous["version"] != task["version"] - 1:
                raise CoordinationError("task changed concurrently; reread state")
            connection.execute(
                "INSERT OR REPLACE INTO tasks VALUES (?, ?)", (task["id"], _encode(task))
            )
            connection.execute(
                "INSERT INTO events(task_id,data) VALUES (?, ?)",
                (
                    task["id"],
                    _encode(
                        {
                            "event": event,
                            "task_version": task["version"],
                            "status": task["status"],
                            "attempt": task["attempt"],
                            "turn_id": task.get("turn_id"),
                            "recorded_at": datetime.now(UTC).isoformat(),
                        }
                    ),
                ),
            )

    def create(self, root: Path, order: object) -> dict[str, Any]:
        root = root.resolve()
        validated = validate_order(order)
        files = _files(root)
        task = {
            "schema_version": 1,
            "id": _id(),
            "version": 1,
            "root": str(root),
            "order": validated,
            "status": "assigned",
            "attempt": None,
            "report": None,
            "verification": None,
            "review": None,
            "initial_files": {name: _digest(data) for name, data in files.items()},
            "source_commit": snapshot(root, files),
            "workspace": None,
        }
        self._record(task, "created")
        return task

    def get(self, task_id: str) -> dict[str, Any]:
        with self._connect() as connection:
            row = connection.execute("SELECT data FROM tasks WHERE id=?", (task_id,)).fetchone()
        if row is None:
            raise CoordinationError("unknown task")
        task: dict[str, Any] = json.loads(row[0])
        return task

    def events(self, task_id: str, *, after: int = 0, limit: int = 100) -> list[dict[str, Any]]:
        if after < 0 or not 1 <= limit <= 1000:
            raise CoordinationError("after must be nonnegative; limit must be between 1 and 1000")
        self.get(task_id)
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT sequence,data FROM events WHERE task_id=? AND sequence>? "
                "ORDER BY sequence LIMIT ?",
                (task_id, after, limit),
            ).fetchall()
        return [{"sequence": row[0], **json.loads(row[1])} for row in rows]

    def view(self, task: dict[str, Any]) -> dict[str, Any]:
        """Bound default model-facing output independently of raw test-log size."""
        verification = task["verification"]
        summary = None
        if verification:
            cases = verification.get("test_results") or []
            failed = [case["test_id"] for case in cases if case["outcome"] in {"failed", "error"}]
            summary = {
                "run_id": verification["run_id"],
                "outcome": verification["outcome"],
                "exit_code": verification["exit_code"],
                "cases": len(cases) if verification.get("test_results") is not None else None,
                "failed_count": len(failed),
                "failed_test_ids": [name[:240] for name in failed[:10]],
                "failure_list_truncated": len(failed) > 10,
                "artifact_ref": f"artifacts/{verification['run_id']}/manifest.json",
                "environment": verification.get("environment"),
            }
        observation = task.get("worker_observation")
        if observation:
            observation = dict(observation)
            for field in ("changed_paths", "outside_scope"):
                paths = observation[field]
                observation[field + "_count"] = len(paths)
                observation[field] = [path[:240] for path in paths[:20]]
                observation[field + "_truncated"] = len(paths) > 20
        return {
            "schema_version": 1,
            "id": task["id"],
            "version": task["version"],
            "status": task["status"],
            "attempt": task["attempt"],
            "report": task["report"],
            "verification": summary,
            "review": task["review"],
            "worker_observation": observation,
            "execution": task.get("execution"),
            "interruption": task.get("interruption"),
            "reconciliation": task.get("reconciliation"),
            "workspace": task.get("workspace"),
            "session_binding": task.get("session_binding"),
            "turn_id": task.get("turn_id"),
        }

    def sessions(self, *, limit: int = 100) -> list[dict[str, Any]]:
        """Return harness-known bindings, not arbitrary private runtime sessions."""
        if not 1 <= limit <= 1000:
            raise CoordinationError("limit must be between 1 and 1000")
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT data FROM tasks ORDER BY rowid DESC LIMIT ?", (limit,)
            ).fetchall()
        return [
            {
                "task_id": task["id"],
                "status": task["status"],
                "binding": task.get("session_binding"),
                "turns": task.get("turns", [])[-10:],
                "turn_count": len(task.get("turns", [])),
                "turns_truncated": len(task.get("turns", [])) > 10,
                "legacy_session_ids": (task.get("runtime_usage") or {}).get("session_ids", []),
            }
            for task in (json.loads(row[0]) for row in rows)
        ]

    def dispatch(
        self, task_id: str, *, command: Sequence[str] | None = None, model: str | None = None
    ) -> dict[str, Any]:
        return self._execute_worker(task_id, command=command, model=model)

    def followup(self, task_id: str, message: str) -> dict[str, Any]:
        if not message.strip() or len(message.encode()) > 4096:
            raise CoordinationError("follow-up must contain 1–4096 UTF-8 bytes")
        return self._execute_worker(task_id, followup_message=message)

    def _execute_worker(
        self,
        task_id: str,
        *,
        command: Sequence[str] | None = None,
        model: str | None = None,
        followup_message: str | None = None,
    ) -> dict[str, Any]:
        task = self.get(task_id)
        continuing = followup_message is not None
        binding: dict[str, Any] = task.get("session_binding") or {}
        if continuing:
            if task["status"] not in {
                "reported",
                "verified",
                "verification_failed",
                "changes_requested",
            }:
                raise CoordinationError("follow-up requires a completed unaccepted turn")
            if not binding or binding["attempt_id"] != task["attempt"]:
                raise CoordinationError("no trusted session binding for this attempt")
            if binding["workspace"] != task.get("workspace"):
                raise CoordinationError("session workspace binding mismatch")
            if binding["order_sha256"] != _digest(_encode(task["order"]).encode()):
                raise CoordinationError("work order changed; create a new assignment")
            if not Path(binding["workspace"]).is_dir():
                raise CoordinationError("bound workspace is missing")
            observation = task.get("worker_observation")
            if (
                not observation
                or _identity(_files(Path(binding["workspace"]))) != observation["source_identity"]
            ):
                raise CoordinationError("workspace changed since last worker turn")
            model = binding["model"]
        elif task["status"] not in {"assigned", "changes_requested"}:
            raise CoordinationError("dispatch requires assigned or changes_requested state")
        attempt_id = task["attempt"] if continuing else _id()
        turn_id = _id()
        directory = self.store / "artifacts" / attempt_id
        if continuing:
            directory = directory / "turns" / turn_id
        directory.mkdir(parents=True)
        report_path = directory / "worker-report.json"
        prompt = (
            "Execute this bounded work order in the current repository. Preserve unrelated files. "
            "Do not commit or push. Do not modify acceptance tests to weaken their assertions. "
            "Write a JSON report to " + str(report_path) + ". "
            "Report must have exactly action, state, result (nonempty strings), unresolved and "
            "evidence (string arrays). Evidence entries identify repository-relative files or "
            "artifacts supporting claims. Maximum serialized report size 4096 UTF-8 bytes. "
            "Distinguish observed facts from recommendations. The harness independently verifies. "
            "If blocked, report the blocker rather than claiming success. Work order:\n"
            + _encode(task["order"])
        )
        if continuing:
            prompt += "\nFollow-up within unchanged assignment:\n" + str(followup_message)
        argv = (
            list(command)
            if command is not None
            else [
                "opencode",
                "run",
                "--auto",
                "--format",
                "json",
                "--standalone",
                *(["--model", model] if model else []),
                *(["--session", binding["session_id"]] if continuing else []),
                prompt,
            ]
        )
        if not argv:
            raise CoordinationError("empty worker command")
        source = Path(task.get("workspace") or task["root"])
        source_commit = (
            None
            if continuing
            else (
                snapshot(source, _files(source))
                if task.get("workspace")
                else task.get("source_commit") or snapshot(source, _files(source))
            )
        )
        workspace = (
            Path(binding["workspace"]) if continuing else self.store / "worktrees" / attempt_id
        )
        workspace.parent.mkdir(parents=True, exist_ok=True)
        prompt += (
            "\nAssigned workspace: " + str(workspace)
            + ". Read and edit only this checkout. Paths in the work order are relative to it. "
            "Do not edit another checkout or the harness's own source fixtures."
        )
        if command is None:
            argv[-1] = prompt
        # Prepare files before claiming the task: failure here must not imply a launch.
        (directory / "work-order.json").write_text(_encode(task["order"]), encoding="utf-8")
        (directory / "prompt.txt").write_text(prompt, encoding="utf-8")
        task.update(
            status="starting",
            attempt=attempt_id,
            report=None,
            verification=None,
            review=None,
            worker_observation=None,
            runtime_usage=None,
            interruption=None,
            reconciliation=None,
            workspace=str(workspace),
            turn_id=turn_id,
            session_binding=binding if continuing else None,
            execution={
                "attempt_id": attempt_id,
                "turn_id": turn_id,
                "owner_pid": os.getpid(),
                "pid": None,
                "launch_observed_at": None,
            },
        )
        task["version"] += 1
        self._record(task, "dispatch_claimed")
        exit_code: int | None = None
        error: str | None = None
        process: subprocess.Popen[bytes] | None = None
        try:
            if source_commit is not None:
                provision(Path(task["root"]), workspace, source_commit)
            with (
                (directory / "stdout.log").open("wb") as out,
                (directory / "stderr.log").open("wb") as err,
            ):
                process = subprocess.Popen(
                    argv,
                    cwd=workspace,
                    env=dict(os.environ, PWD=str(workspace)),
                    stdin=subprocess.PIPE if command is not None else subprocess.DEVNULL,
                    stdout=out,
                    stderr=err,
                )
                task["execution"].update(
                    pid=process.pid, launch_observed_at=datetime.now(UTC).isoformat()
                )
                task["status"] = "running"
                task["version"] += 1
                self._record(task, "worker_started")
                process.communicate(input=prompt.encode() if command is not None else None)
                exit_code = process.returncode
            if exit_code != 0:
                raise CoordinationError(f"worker process exited {exit_code}")
            task["report"] = validate_report(read_report(report_path))
        except (OSError, ValueError) as failure:
            if process is not None and exit_code is None:
                self._interrupted(task, str(failure))
                raise CoordinationError(
                    "worker launch/completion is uncertain; reconcile first"
                ) from failure
            error = str(failure)[:500]
        except BaseException as failure:
            self._interrupted(task, type(failure).__name__)
            raise
        task.update(status="worker_failed" if error else "reported")
        current = _files(workspace) if workspace.exists() else {}
        current_hashes = {name: _digest(data) for name, data in current.items()}
        changed = [
            name
            for name in sorted(set(task["initial_files"]) | set(current_hashes))
            if task["initial_files"].get(name) != current_hashes.get(name)
        ]
        outside = [
            name
            for name in changed
            if not any(fnmatchcase(name, pattern) for pattern in task["order"]["scope"])
        ]
        if outside:
            error = "worker changed paths outside assigned scope"
            task["status"] = "worker_failed"
        task["worker_observation"] = {
            "exit_code": exit_code,
            "error": error,
            "artifact_id": attempt_id,
            "artifact_ref": directory.relative_to(self.store).as_posix(),
            "source_identity": _identity(current),
            "changed_paths": changed,
            "outside_scope": outside,
        }
        if command is None:
            permissions = permission_observation(
                directory / "stdout.log",
                (directory / "stdout.log").relative_to(self.store).as_posix(),
            )
            task["worker_observation"]["permissions"] = permissions
            if permissions["denied_record_count"] and task["status"] == "worker_failed":
                task["worker_observation"]["recovery"] = {
                    "reason": "worker_failed_with_observed_denials",
                    "next_action": (
                        "Inspect the referenced tool errors and preserved workspace. "
                        "A denial may not explain every failure. Review required capabilities "
                        "before a new attempt; do not automatically retry or widen permissions."
                    ),
                }
            task["runtime_usage"] = opencode_usage(directory / "stdout.log")
            ids = task["runtime_usage"]["session_ids"]
            if continuing and ids != [binding["session_id"]]:
                task["status"] = "worker_failed"
                task["worker_observation"]["error"] = "runtime session identity mismatch"
                task["session_binding"] = None
            elif len(ids) == 1 and model and task["status"] == "reported":
                task["session_binding"] = {
                    "session_id": ids[0],
                    "attempt_id": attempt_id,
                    "workspace": str(workspace),
                    "model": model,
                    "order_sha256": _digest(_encode(task["order"]).encode()),
                }
        task.setdefault("turns", []).append(
            {
                "turn_id": turn_id,
                "attempt_id": attempt_id,
                "workspace": str(workspace),
                "artifact_ref": directory.relative_to(self.store).as_posix(),
                "session_id": (task.get("session_binding") or {}).get("session_id"),
                "status": task["status"],
                "usage": task.get("runtime_usage"),
                "permissions": (task.get("worker_observation") or {}).get("permissions"),
            }
        )
        task["version"] += 1
        self._record(task, "dispatch_finished")
        return task

    def _interrupted(self, task: dict[str, Any], reason: str) -> None:
        """Best effort only: a dead parent/database cannot promise a final write."""
        current = self.get(task["id"])
        if current["attempt"] != task["attempt"] or current["status"] not in {
            "starting",
            "running",
        }:
            return
        current.update(status="unknown", interruption=reason[:500], execution=task.get("execution"))
        current["version"] += 1
        self._record(current, "dispatch_interrupted")

    def recover(self, task_id: str, *, confirm_stopped: bool, reason: str) -> dict[str, Any]:
        """Explicit operator reconciliation, never PID-based automatic relaunch."""
        task = self.get(task_id)
        if task["status"] not in {"starting", "running", "unknown"}:
            raise CoordinationError("recovery requires an unresolved dispatch")
        if not confirm_stopped or not reason.strip():
            raise CoordinationError(
                "confirm the worker and descendants stopped and provide evidence"
            )
        task.update(
            status="changes_requested",
            reconciliation={
                "confirmed_stopped": True,
                "reason": reason,
                "attempt_id": task["attempt"],
            },
        )
        task["version"] += 1
        self._record(task, "dispatch_reconciled")
        return task

    def verify(self, task_id: str) -> dict[str, Any]:
        task = self.get(task_id)
        if task["status"] not in {"reported", "verified", "verification_failed"}:
            raise CoordinationError("verification requires a worker report")
        root = Path(task.get("workspace") or task["root"])
        files = _files(root)
        source_id = _identity(files)
        if source_id != task["worker_observation"]["source_identity"]:
            raise CoordinationError("source changed after worker report; request a new attempt")
        run_id = _id()
        directory = self.store / "artifacts" / run_id
        directory.mkdir(parents=True)
        manifest: dict[str, Any] = {
            "schema_version": 1,
            "run_id": run_id,
            "task_id": task_id,
            "attempt_id": task["attempt"],
            "source_identity": source_id,
            "turn_id": task.get("turn_id"),
            "command": task["order"]["verify"],
            "outcome": "running",
            "exit_code": None,
            "test_results": None,
        }
        manifest_path = directory / "manifest.json"
        manifest_path.write_text(_encode(manifest), encoding="utf-8")
        task.update(status="verifying", verification=manifest)
        task["version"] += 1
        self._record(task, "verification_started")
        try:
            with tempfile.TemporaryDirectory(prefix="harness-verify-") as temporary:
                snapshot = Path(temporary)
                for name, data in files.items():
                    target = snapshot / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(data)
                    shutil.copymode(root / name, target)
                argv = [
                    item.replace("{junit}", str(directory / "junit.xml"))
                    for item in manifest["command"]
                ]
                environment = None
                if "environment" in task["order"]:
                    environment = ComposeEnvironment(
                        snapshot, directory, run_id, task["order"]["environment"]
                    )
                    environment.preflight()
                    manifest["environment"] = environment.phases
                try:
                    ready = environment is None or environment.start()
                    if not ready:
                        manifest["outcome"] = "infrastructure_failed"
                    else:
                        with (
                            (directory / "stdout.log").open("wb") as out,
                            (directory / "stderr.log").open("wb") as err,
                        ):
                            result = subprocess.run(
                                argv,
                                cwd=snapshot,
                                stdout=out,
                                stderr=err,
                                check=False,
                                env=dict(
                                    environment.environment() if environment else os.environ,
                                    PWD=str(snapshot),
                                ),
                            )
                        manifest["exit_code"] = result.returncode
                        manifest["outcome"] = "passed" if result.returncode == 0 else "failed"
                        if "{junit}" in " ".join(manifest["command"]):
                            manifest["test_results"] = _junit(directory / "junit.xml")
                            if any(
                                item["outcome"] in {"failed", "error"}
                                for item in manifest["test_results"]
                            ):
                                manifest["outcome"] = "failed"
                finally:
                    if environment is not None and not environment.finish():
                        manifest["outcome"] = "cleanup_failed"
        except (OSError, ValueError, ET.ParseError) as failure:
            manifest.update(outcome="incomplete", error=str(failure)[:500])
        manifest["artifacts"] = {
            file.name: _digest(file.read_bytes())
            for file in sorted(directory.iterdir())
            if file.name != "manifest.json"
        }
        manifest_path.write_text(_encode(manifest), encoding="utf-8")
        task.update(
            status="verified" if manifest["outcome"] == "passed" else "verification_failed",
            verification=manifest,
        )
        task["version"] += 1
        self._record(task, "verification_finished")
        return task

    def review(self, task_id: str, *, accept: bool, reason: str) -> dict[str, Any]:
        task = self.get(task_id)
        if not reason.strip():
            raise CoordinationError("review requires a reason")
        if accept:
            if task["status"] != "verified":
                raise CoordinationError("acceptance requires passed verification")
            root = Path(task.get("workspace") or task["root"])
            if _identity(_files(root)) != task["verification"]["source_identity"]:
                raise CoordinationError("verification is stale")
        elif task["status"] in {"starting", "running", "unknown", "verifying", "accepted"}:
            raise CoordinationError("cannot request changes in this state")
        task.update(
            status="accepted" if accept else "changes_requested",
            review={"accepted": accept, "reason": reason},
        )
        task["version"] += 1
        self._record(task, "reviewed")
        return task


def _junit(path: Path) -> list[dict[str, str]]:
    if not path.exists() or path.stat().st_size > 10_000_000:
        raise CoordinationError("JUnit report missing or exceeds 10 MB parser bound")
    root = ET.parse(path).getroot()
    results = []
    for case in root.iter("testcase"):
        outcome = "passed"
        for tag in ("skipped", "failure", "error"):
            if case.find(tag) is not None:
                outcome = {"failure": "failed"}.get(tag, tag)
        results.append(
            {
                "test_id": case.get("classname", "") + "::" + case.get("name", ""),
                "outcome": outcome,
            }
        )
    if not results:
        raise CoordinationError("JUnit contains no test cases")
    return results
