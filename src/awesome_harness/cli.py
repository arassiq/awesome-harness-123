"""Command-line interface for awesome-harness-123."""

from __future__ import annotations

import argparse
import json
import platform
import shutil
import sys
from collections.abc import Sequence
from pathlib import Path

from awesome_harness import __version__
from awesome_harness.bootstrap import initialize
from awesome_harness.config import HarnessConfigError, load_config
from awesome_harness.coordination import CoordinationError, Coordinator
from awesome_harness.local_install import (
    LocalInstallError,
    disable_local_install,
    enable_local_install,
    git_context,
    is_local_install,
    private_directories_absent,
    record_managed_paths,
)
from awesome_harness.managed import ManagedStateError, apply, plan, status
from awesome_harness.norm_search import rank_norms
from awesome_harness.norms import (
    NormValidationError,
    ScopeContext,
    build_norm_index,
    norm_manifest,
    render_norm_bundle,
)
from awesome_harness.runtime import inspect_opencode
from awesome_harness.validate import validate_repository


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="harness",
        description="Initialize, inspect, and evaluate development-agent harnesses.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser("init", help="install the portable project baseline")
    init_parser.add_argument("path", nargs="?", default=".")
    init_parser.add_argument("--dry-run", action="store_true")
    visibility = init_parser.add_mutually_exclusive_group()
    visibility.add_argument(
        "--local",
        action="store_true",
        dest="local_install",
        default=True,
        help="keep harness control files clone-local (default)",
    )
    visibility.add_argument(
        "--tracked",
        action="store_false",
        dest="local_install",
        help="leave initialized files visible to Git for project use",
    )
    init_parser.add_argument(
        "--apply",
        action="store_true",
        dest="apply_now",
        help="apply generated runtime projections after initialization",
    )

    plan_parser = subparsers.add_parser("plan", help="preview managed runtime projections")
    plan_parser.add_argument("path", nargs="?", default=".")
    plan_parser.add_argument("--json", action="store_true", dest="as_json")

    apply_parser = subparsers.add_parser("apply", help="apply managed runtime projections")
    apply_parser.add_argument("path", nargs="?", default=".")

    status_parser = subparsers.add_parser("status", help="show managed projection status")
    status_parser.add_argument("path", nargs="?", default=".")
    status_parser.add_argument("--json", action="store_true", dest="as_json")

    norms_parser = subparsers.add_parser("norms", help="validate and resolve coding norms")
    norms_subparsers = norms_parser.add_subparsers(dest="norms_command", required=True)
    norms_validate = norms_subparsers.add_parser("validate", help="validate a norm library")
    norms_validate.add_argument("root", nargs="?", default=".")
    norms_validate.add_argument("--json", action="store_true", dest="as_json")
    catalog = norms_subparsers.add_parser("catalog", help="find small norm previews by topic")
    catalog.add_argument("root", nargs="?", default=".")
    lookup = catalog.add_mutually_exclusive_group(required=True)
    lookup.add_argument("--query", "--intent", dest="intent", help="rank partial word matches")
    lookup.add_argument("--all-terms", dest="literal", help="require every term in metadata")
    lookup.add_argument("--neighbors", metavar="ID", help="preview one hop from a visible norm")
    catalog.add_argument("--after", default="", help="resume after this stable norm ID")
    catalog.add_argument("--include-drafts", action="store_true")
    read = norms_subparsers.add_parser("read", help="read one visible norm by exact ID")
    read.add_argument("root", nargs="?", default=".")
    read.add_argument("--id", required=True)
    read.add_argument("--include-drafts", action="store_true")
    norms_resolve = norms_subparsers.add_parser("resolve", help="resolve norms for a task scope")
    norms_resolve.add_argument("root", nargs="?", default=".")
    norms_resolve.add_argument("--area")
    norms_resolve.add_argument("--language")
    norms_resolve.add_argument("--path")
    norms_resolve.add_argument("--task")
    norms_resolve.add_argument("--include-drafts", action="store_true")
    norms_resolve.add_argument("--include-on-demand", action="store_true")
    norms_resolve.add_argument("--json", action="store_true", dest="as_json")

    validate_parser = subparsers.add_parser("validate", help="validate repository structure")
    validate_parser.add_argument("path", nargs="?", default=".")
    validate_parser.add_argument("--json", action="store_true", dest="as_json")

    doctor_parser = subparsers.add_parser("doctor", help="inspect local prerequisites")
    doctor_parser.add_argument("--json", action="store_true", dest="as_json")

    subparsers.add_parser("eval", help="show the current evaluation scaffold")
    task_parser = subparsers.add_parser("task", help="experimental bounded worker coordination")
    task_parser.add_argument("--store", type=Path, default=Path(".harness/runs/coordination"))
    tasks = task_parser.add_subparsers(dest="operation", required=True)
    create_task = tasks.add_parser("create")
    create_task.add_argument("order", type=Path)
    create_task.add_argument("--root", type=Path, required=True)
    sessions_parser = tasks.add_parser("sessions", help="list harness-known session bindings")
    sessions_parser.add_argument("--limit", type=int, default=100)
    for operation in ("show", "events", "verify", "dispatch", "review", "recover", "followup"):
        task_command = tasks.add_parser(operation)
        task_command.add_argument("task_id")
        if operation == "followup":
            task_command.add_argument("--message", required=True)
        if operation == "events":
            task_command.add_argument("--after", type=int, default=0)
            task_command.add_argument("--limit", type=int, default=100)
        if operation == "recover":
            task_command.add_argument("--confirm-stopped", action="store_true")
            task_command.add_argument("--reason", required=True)
        if operation == "dispatch":
            task_command.add_argument("--model")
            task_command.add_argument("--command", nargs=argparse.REMAINDER, dest="worker_command")
        if operation == "review":
            task_command.add_argument("--accept", action="store_true")
            task_command.add_argument("--reason", required=True)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "task":
        return _run_task(args)
    if args.command == "init":
        return _run_init(
            Path(args.path),
            dry_run=args.dry_run,
            apply_now=args.apply_now,
            local_install=args.local_install,
        )
    if args.command == "plan":
        return _run_projection_command("plan", Path(args.path), as_json=args.as_json)
    if args.command == "apply":
        return _run_apply(Path(args.path))
    if args.command == "status":
        return _run_projection_command("status", Path(args.path), as_json=args.as_json)
    if args.command == "norms":
        return _run_norms(args)
    if args.command == "validate":
        return _run_validate(Path(args.path), as_json=args.as_json)
    if args.command == "doctor":
        return _run_doctor(as_json=args.as_json)
    if args.command == "eval":
        print("Eval runner scaffolded. See evals/README.md and evals/cases/smoke.json.")
        return 0
    return 2


def _run_task(args: argparse.Namespace) -> int:
    try:
        coordinator = Coordinator(args.store)
        operation = args.operation
        if operation == "sessions":
            print(json.dumps(coordinator.sessions(limit=args.limit)))
            return 0
        if operation == "create":
            result = coordinator.create(
                args.root, json.loads(args.order.read_text(encoding="utf-8"))
            )
        elif operation == "events":
            print(json.dumps(coordinator.events(args.task_id, after=args.after, limit=args.limit)))
            return 0
        elif operation == "recover":
            result = coordinator.recover(
                args.task_id, confirm_stopped=args.confirm_stopped, reason=args.reason
            )
        elif operation == "dispatch":
            result = coordinator.dispatch(
                args.task_id, command=args.worker_command, model=args.model
            )
        elif operation == "followup":
            result = coordinator.followup(args.task_id, args.message)
        elif operation == "verify":
            result = coordinator.verify(args.task_id)
        elif operation == "review":
            result = coordinator.review(args.task_id, accept=args.accept, reason=args.reason)
        else:
            result = coordinator.get(args.task_id)
        print(json.dumps(coordinator.view(result), ensure_ascii=False))
        failed = result["status"] in {"worker_failed", "verification_failed"}
        return 1 if operation in {"dispatch", "followup", "verify"} and failed else 0
    except (CoordinationError, OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2


def _run_init(path: Path, *, dry_run: bool, apply_now: bool, local_install: bool) -> int:
    if dry_run and apply_now:
        print("error: --dry-run and --apply cannot be combined", file=sys.stderr)
        return 2
    root = path.resolve()
    try:
        whole_directories = private_directories_absent(root)
        if local_install:
            git_context(root)
        created = initialize(
            root,
            dry_run=dry_run,
            private_scaffold=local_install,
        )
        if not dry_run:
            if local_install:
                enable_local_install(root, created, whole_directories)
            else:
                disable_local_install(root)
    except (ValueError, LocalInstallError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    verb = "Would initialize" if dry_run else "Initialized"
    if not created:
        print("Harness metadata already initialized; no files changed.")
    else:
        for created_path in created:
            print(f"{verb}: {created_path}")
    return _run_apply(root) if apply_now else 0


def _run_projection_command(command: str, path: Path, *, as_json: bool) -> int:
    try:
        root = path.resolve()
        changes = plan(root) if command == "plan" else status(root)
    except (HarnessConfigError, ManagedStateError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    if as_json:
        print(json.dumps([change.as_dict(root) for change in changes], indent=2))
    else:
        for change in changes:
            relative = change.path.relative_to(root)
            print(f"{change.action.upper():8} {relative}: {change.reason}")
    return 1 if any(change.action == "conflict" for change in changes) else 0


def _run_apply(path: Path) -> int:
    try:
        root = path.resolve()
        if is_local_install(root):
            git_context(root)
        result = apply(root)
        record_managed_paths(root, result.written)
    except (HarnessConfigError, LocalInstallError, ManagedStateError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    if not result.written:
        print("Managed runtime projections already match desired state.")
        return 0
    for written in result.written:
        print(f"Applied: {written.relative_to(root)}")
    return 0


def _run_norms(args: argparse.Namespace) -> int:
    try:
        config = load_config(Path(args.root))
        index = build_norm_index(config.norms.source)
        if args.norms_command == "validate":
            if args.as_json:
                print(json.dumps({"source": str(config.norms.source), "count": len(index.norms)}))
            else:
                print(f"Validated {len(index.norms)} norms from {config.norms.source}")
            return 0
        include_drafts = bool(args.include_drafts or config.norms.include_drafts)
        if args.norms_command in {"catalog", "read"}:
            visible = [n for n in index.norms if n.status == "active"
                       or (include_drafts and n.status == "draft")]
            if args.norms_command == "read":
                card = next((n for n in visible if n.id == args.id), None)
                if card is None:
                    raise NormValidationError("unknown or unavailable norm ID")
                print(render_norm_bundle([card]), end="")
                return 0
            terms = (args.literal or "").casefold().split()
            if not terms and args.neighbors is None and args.intent is None:
                raise NormValidationError("catalog query cannot be blank")
            if args.intent is not None:
                if not args.intent.strip():
                    raise NormValidationError("catalog intent cannot be blank")
                visible = rank_norms(visible, args.intent)
                if args.after:
                    positions = {n.id: i for i, n in enumerate(visible)}
                    if args.after not in positions:
                        raise NormValidationError("cursor not found in ranked results")
                    visible = visible[positions[args.after] + 1:]
            edge_labels: dict[str, set[str]] = {}
            if args.neighbors is not None:
                origin = next((n for n in visible if n.id == args.neighbors), None)
                if origin is None:
                    raise NormValidationError("unknown or unavailable norm ID")
                for edge in origin.relations:
                    edge_labels.setdefault(edge.target, set()).add(edge.type)
                for candidate in visible:
                    for edge in candidate.relations:
                        if edge.target == origin.id and edge.type in {"related_to", "example_of"}:
                            label = "has_example" if edge.type == "example_of" else "related_to"
                            edge_labels.setdefault(candidate.id, set()).add(label)
            hits = []
            for norm in visible:
                if (args.intent is None and norm.id <= args.after) or (
                    args.neighbors is not None and norm.id not in edge_labels
                ):
                    continue
                label = " ".join((norm.id, norm.title, norm.summary, *norm.scope.areas)).casefold()
                if all(term in label for term in terms):
                    hits.append(norm)
                    if len(hits) == 6:
                        break
            print(json.dumps({
                "items": [
                    {"id": n.id, "title": n.title, "path": str(n.source_path.relative_to(
                        config.norms.source)), "delivery": n.delivery,
                     **({"via": sorted(edge_labels[n.id])} if args.neighbors is not None else {})}
                    for n in hits[:5]
                ],
                "next_after": hits[4].id if len(hits) > 5 else None,
            }))
            return 0
        resolved = index.resolve(
            ScopeContext(
                area=args.area,
                language=args.language,
                path=args.path,
                task=args.task,
            ),
            include_drafts=include_drafts,
            include_on_demand=args.include_on_demand,
        )
        if args.as_json:
            print(json.dumps(norm_manifest(resolved), indent=2))
        else:
            print(render_norm_bundle(resolved), end="")
        return 0
    except (HarnessConfigError, NormValidationError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2


def _run_validate(path: Path, *, as_json: bool) -> int:
    checks = validate_repository(path)
    if as_json:
        print(json.dumps([check.__dict__ for check in checks], indent=2))
    else:
        for check in checks:
            marker = "PASS" if check.ok else "FAIL"
            print(f"[{marker}] {check.name}: {check.detail}")
    return 0 if all(check.ok for check in checks) else 1


def _run_doctor(*, as_json: bool) -> int:
    report = {
        "harness_version": __version__,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "git": shutil.which("git"),
        "uv": shutil.which("uv"),
        "opencode": inspect_opencode().as_dict(),
    }
    if as_json:
        print(json.dumps(report, indent=2))
    else:
        for key, value in report.items():
            print(f"{key}: {value or 'not found'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
