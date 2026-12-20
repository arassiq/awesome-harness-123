"""Prepare isolated arms and grade the two candidate JSON files with a trusted mock fixture."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

CASE = Path(__file__).resolve().parents[1] / "evals/cases/iac-s3"
NAMES = ("storage.tf.json", "access.tf.json")
ARMS = ("frontier", "sequential", "parallel")
TYPES = {
    "aws_s3_bucket",
    "aws_s3_bucket_versioning",
    "aws_s3_bucket_server_side_encryption_configuration",
    "aws_s3_bucket_public_access_block",
    "aws_s3_bucket_ownership_controls",
}
EXPRESSIONS = {
    "${var.bucket_name}",
    "${aws_s3_bucket.documents.id}",
    "${aws_s3_bucket.documents.arn}/uploads/*",
}


def read_candidate(root: Path, name: str) -> dict:
    path = root / name
    if path.is_symlink() or path.stat().st_size > 65536:
        raise ValueError("candidate must be a bounded regular JSON file")

    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate JSON key")
            result[key] = value
        return result

    obj = json.loads(path.read_text(), object_pairs_hook=unique)
    if not isinstance(obj, dict):
        raise ValueError("candidate must contain an object")
    return obj


def check_candidates(root: Path) -> dict[str, bool]:
    storage, access = (read_candidate(root, name) for name in NAMES)
    # Only the known provider resource types and one data source may reach the evaluator.
    if set(storage) != {"resource"} or set(storage["resource"]) != TYPES:
        raise ValueError("unexpected storage configuration")
    if set(access) != {"data"} or set(access["data"]) != {"aws_iam_policy_document"}:
        raise ValueError("unexpected access configuration")
    if any(set(value) != {"documents"} for value in storage["resource"].values()):
        raise ValueError("unexpected resource address")
    if set(access["data"]["aws_iam_policy_document"]) != {"uploads"}:
        raise ValueError("unexpected IAM document address")

    def guard(value):
        if isinstance(value, dict):
            for key, item in value.items():
                if (
                    key
                    in {
                        "provisioner",
                        "connection",
                        "provider",
                        "count",
                        "for_each",
                        "lifecycle",
                        "depends_on",
                    }
                    or "$" in key
                    or "%" in key
                ):
                    raise ValueError("unsupported executable or dynamic configuration")
                guard(item)
        elif isinstance(value, list):
            for item in value:
                guard(item)
        elif isinstance(value, str) and ("$" in value or "%" in value) and value not in EXPRESSIONS:
            raise ValueError("unsupported interpolation")

    guard(storage)
    guard(access)
    policy = access["data"]["aws_iam_policy_document"]["uploads"]
    # Mock data sources do not evaluate the real policy document. Grade its effective
    # statement directly, allowing list/block representation and action ordering.
    if set(policy) != {"statement"}:
        raise ValueError("unexpected policy fields")
    statement = policy["statement"]
    if isinstance(statement, list):
        if len(statement) != 1:
            raise ValueError("expected one statement")
        statement = statement[0]
    return {
        "policy_fields": set(statement) <= {"sid", "effect", "actions", "resources"},
        "policy_effect": statement.get("effect", "Allow") == "Allow",
        "policy_actions": sorted(statement.get("actions", [])) == ["s3:GetObject", "s3:PutObject"],
        "policy_prefix": statement.get("resources") == ["${aws_s3_bucket.documents.arn}/uploads/*"],
    }


def prepare(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=False)
    for arm in ARMS:
        shutil.copytree(CASE / "starter", output / arm)
    (output / "task.md").write_bytes((CASE / "task.md").read_bytes())
    paths = [
        CASE / "task.md",
        CASE / "acceptance.tofutest.hcl",
        *(CASE / "starter").iterdir(),
        Path(__file__),
    ]
    manifest = {
        str(p.relative_to(CASE)) if p.is_relative_to(CASE) else p.name: hashlib.sha256(
            p.read_bytes()
        ).hexdigest()
        for p in paths
    }
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2))


def grade(candidate: Path, output: Path, mirror: Path | None = None) -> dict:
    start = time.monotonic()
    output.mkdir(parents=True, exist_ok=False)
    result: dict = {"status": "rejected", "checks": {}, "commands": []}
    try:
        result["checks"] = check_candidates(candidate)
        if not all(result["checks"].values()):
            return result
        fixed = {p.name for p in (CASE / "starter").iterdir()}
        if any(
            (candidate / name).is_symlink()
            or (candidate / name).read_bytes() != (CASE / "starter" / name).read_bytes()
            for name in fixed - set(NAMES)
        ):
            raise ValueError("fixed interface/provider changed")
        if any(p.name not in fixed for p in candidate.iterdir()):
            raise ValueError("unexpected candidate path")
        with tempfile.TemporaryDirectory(prefix="iac-grade-") as directory:
            root = Path(directory)
            for name in fixed:
                source = candidate if name in NAMES else CASE / "starter"
                shutil.copyfile(source / name, root / name)
            shutil.copyfile(CASE / "acceptance.tofutest.hcl", root / "acceptance.tofutest.hcl")
            # Never inherit credentials, provider dev overrides, TF_CLI_ARGS or remote state.
            home = root / "home"
            home.mkdir()
            cli_config = root / "tofu.rc"
            cli_config.write_text("disable_checkpoint = true\n")
            env = {
                "PATH": os.environ["PATH"],
                "HOME": str(home),
                "TF_CLI_CONFIG_FILE": str(cli_config),
                "TF_IN_AUTOMATION": "1",
                "AWS_EC2_METADATA_DISABLED": "true",
            }
            init = ["tofu", "init", "-backend=false", "-input=false", "-no-color"]
            if mirror:
                init.append("-plugin-dir=" + str(mirror.resolve()))
            for phase, command in [
                ("init", init),
                ("validate", ["tofu", "validate", "-no-color"]),
                ("mock", ["tofu", "test", "-json", "-filter=acceptance.tofutest.hcl"]),
            ]:
                run = subprocess.run(
                    command, cwd=root, env=env, capture_output=True, text=True, timeout=180
                )
                (output / f"{phase}.stdout").write_text(run.stdout)
                (output / f"{phase}.stderr").write_text(run.stderr)
                result["commands"].append({"phase": phase, "exit": run.returncode})
                if run.returncode:
                    result["status"] = "setup_failed" if phase == "init" else "failed_checks"
                    return result
            result["status"] = "pass"
    except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as exc:
        result["error"] = str(exc)[:500]
    finally:
        result["seconds"] = round(time.monotonic() - start, 3)
        (output / "result.json").write_text(json.dumps(result, indent=2))
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    setup = sub.add_parser("prepare")
    setup.add_argument("output", type=Path)
    test = sub.add_parser("grade")
    test.add_argument("workspace", type=Path)
    test.add_argument("output", type=Path)
    test.add_argument("--mirror", type=Path)
    args = parser.parse_args()
    if args.command == "prepare":
        prepare(args.output)
    else:
        result = grade(args.workspace, args.output, args.mirror)
        print(json.dumps(result))
        raise SystemExit(result["status"] != "pass")


if __name__ == "__main__":
    main()
