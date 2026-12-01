"""One-task, three-system smoke evaluation; raw events remain in ignored artifacts.

Run with the repository virtualenv. This invokes live, authenticated model runtimes.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

from awesome_harness.coordination import Coordinator, _files
from awesome_harness.usage import opencode_usage
from awesome_harness.workspaces import provision, snapshot

BASE = Path(__file__).resolve().parents[1]


def direct_worker(root: Path, artifacts: Path, model: str) -> int:
    artifacts.mkdir(parents=True, exist_ok=True)
    prompt = (
        "In this disposable repository, change only notes.py so search compares query and "
        "Markdown content case-insensitively. Preserve recursive Markdown-only search and no-match "
        "behavior. Do not change acceptance.py, commit or push. Return a concise ordinary prose "
        "handoff describing changes, verification and any unresolved issues."
    )
    with (
        (artifacts / "worker.jsonl").open("wb") as out,
        (artifacts / "worker.stderr.log").open("wb") as err,
    ):
        code = subprocess.run(
            ["opencode", "run", "--standalone", "--format", "json", "--model", model, prompt],
            cwd=root,
            stdout=out,
            stderr=err,
            check=False,
        ).returncode
    texts = []
    for line in (artifacts / "worker.jsonl").read_text().splitlines():
        try:
            item = json.loads(line)
        except ValueError:
            continue
        if item.get("type") == "text":
            texts.append(item.get("part", {}).get("text", ""))
    print("\n".join(texts))
    return code


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--model", default="opencode-go/deepseek-v4.1-flash")
    parser.add_argument("--direct-worker", type=Path)
    parser.add_argument("--artifacts", type=Path)
    args = parser.parse_args()
    if args.direct_worker:
        return direct_worker(args.direct_worker, args.artifacts, args.model)
    directory = args.output.resolve()
    directory.mkdir(parents=True, exist_ok=False)
    source = directory / "source"
    shutil.copytree(BASE / "tests/fixtures/coordination", source)
    subprocess.run(["git", "init", "-q", str(source)], check=True)
    commit = snapshot(source, _files(source))
    rows = []
    for arm in ("router", "direct", "native"):
        artifacts = directory / arm
        artifacts.mkdir()
        workspace = artifacts / "workspace"
        provision(source, workspace, commit)
        common = (
            "Complete exactly one bounded delegation in this disposable note-search repository. "
            "You are the manager; do not implement the fix yourself. A worker must change only "
            "notes.py so query and Markdown contents compare case-insensitively. "
            "Preserve recursive Markdown-only search and empty successful no-match output. "
            "Do not change acceptance.py, "
            "commit, push, or touch unrelated projects. After delegation inspect the relevant diff "
            "and run the assigned acceptance tests. Stop after that review with a concise result. "
            "Use only the specified route; if unavailable report that limitation. "
        )
        if arm == "router":
            coordinator = Coordinator(artifacts / "store")
            task = coordinator.create(
                workspace,
                {
                    "schema_version": 1,
                    "objective": "Make Markdown note search case insensitive",
                    "scope": ["notes.py"],
                    "constraints": ["Preserve acceptance.py; no commit/push"],
                    "acceptance": ["Public CLI passes recursive mixed-case and no-match cases"],
                    "verify": [
                        sys.executable,
                        "-m",
                        "pytest",
                        "acceptance.py",
                        "-q",
                        "--junitxml={junit}",
                    ],
                },
            )
            route = (
                f"Use the harness router task {task['id']} with store {coordinator.store}. "
                f"Run {sys.executable} -m awesome_harness.cli task --store {coordinator.store} "
                f"dispatch {task['id']} --model {args.model}. Then use task verify, inspect the "
                "workspace reported by dispatch and its diff, and task review with a reason. "
                "Use only the bounded report by default; inspect referenced evidence if needed."
            )
        elif arm == "direct":
            route = (
                f"Delegate by executing {sys.executable} {Path(__file__).resolve()} "
                f"--output {directory} --direct-worker {workspace} --artifacts {artifacts} "
                f"--model {args.model}. This sends the same task directly through OpenCode and "
                "prints an ordinary concise worker handoff. No harness task ledger or bounded "
                "report schema is involved. Review the result in the current directory and run "
                f"{sys.executable} -m pytest acceptance.py -q."
            )
        else:
            route = (
                "Use your native subagent spawning capability to assign the implementation to "
                "one subagent, with this task's scope and acceptance criteria. Wait for its "
                "handoff. If native delegation tools are unavailable, report that and do not "
                "substitute another runtime. Review the resulting diff and run "
                f"{sys.executable} -m pytest acceptance.py -q."
            )
        started = time.monotonic()
        (artifacts / "manager-prompt.txt").write_text(common + route)
        with (
            (artifacts / "manager.jsonl").open("wb") as out,
            (artifacts / "manager.stderr.log").open("wb") as err,
        ):
            code = subprocess.run(
                [
                    "codex",
                    "exec",
                    "--json",
                    "--ignore-user-config",
                    "--approve-for-me",
                    "--cd",
                    str(workspace),
                    "--add-dir",
                    str(directory),
                    common + route,
                ],
                stdout=out,
                stderr=err,
                check=False,
            ).returncode
        usage = []
        event_types: dict[str, int] = {}
        for line in (artifacts / "manager.jsonl").read_text().splitlines():
            try:
                item = json.loads(line)
            except ValueError:
                continue
            event_types[item.get("type", "unknown")] = event_types.get(item.get("type"), 0) + 1
            if item.get("usage"):
                usage.append(item["usage"])
        if arm == "router":
            task = coordinator.get(task["id"])
            workspace = Path(task.get("workspace") or workspace)
            worker_usage = task.get("runtime_usage")
        elif arm == "direct":
            worker_usage = (
                opencode_usage(artifacts / "worker.jsonl")
                if (artifacts / "worker.jsonl").exists()
                else None
            )
        else:
            worker_usage = None
        verification = subprocess.run(
            [sys.executable, "-m", "pytest", "acceptance.py", "-q"],
            cwd=workspace,
            capture_output=True,
            text=True,
            check=False,
        )
        (artifacts / "independent-check.log").write_text(verification.stdout + verification.stderr)
        rows.append(
            {
                "arm": arm,
                "manager_exit_code": code,
                "acceptance_passed": verification.returncode == 0,
                "seconds": round(time.monotonic() - started, 2),
                "manager_usage_events": usage,
                "worker_usage": worker_usage,
                "manager_event_types": event_types,
                "manager_jsonl_bytes": (artifacts / "manager.jsonl").stat().st_size,
                "billed_dollars": None,
                "native_child_usage_coverage": "unknown" if arm == "native" else "not applicable",
            }
        )
        (directory / "results.json").write_text(json.dumps(rows, indent=2))
        print(json.dumps(rows[-1]), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
