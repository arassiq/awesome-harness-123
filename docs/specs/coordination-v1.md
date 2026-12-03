# Experimental local coordination slice

Status: Implemented baseline for one manager and one worker; not a general autonomous scheduler.
Updated with enforced attempt worktrees and isolated Compose verification.

## Operations and boundaries

`awesome_harness.coordination.Coordinator` exposes create, get, events, dispatch, verify, review,
and bounded view operations. The CLI delegates to these operations; a future API can use the same
layer. SQLite holds versioned task state and ordered lifecycle events. Run-specific directories
hold prompts, work orders, worker output, verification reports, and manifests.

No HTTP server or UI is required. This is a single-host implementation. Supply a shared absolute
`--store` path when invoking commands from different worktrees; the default is relative to the
calling directory. Database transactions reject conflicting task versions and a second dispatch of
an active task. The implementation does not automatically retry, call the frontier model, or merge
worker changes. Dispatch prepares artifacts, atomically claims `starting`, launches with `Popen`,
then records `running` with PID, attempt ID, owner PID, and observed launch time. This confirms
process creation, not model readiness. Caught interruptions record `unknown` when the ledger is
available. A killed parent may leave `starting` or `running`; that is not proof of a live worker.
SQLite and OS process creation are not a single transaction.

Unresolved dispatches block redispatch and ordinary review. Inspect the worker and any descendants
before using explicit operator reconciliation:

```bash
harness task --store /absolute/private/store recover TASK_ID --confirm-stopped --reason "Evidence that this attempt and its descendants have stopped"
```

This records an operator assertion and returns the task to `changes_requested`. It does not kill a
process, infer identity from a potentially reused PID, prove the assertion, or launch a replacement.
Automatic recovery, verification interruption recovery, and cancellation are future work.

## Work order

Create an explicit JSON file with these exact keys:

```json
{
  "schema_version": 1,
  "objective": "Make the note search CLI match case-insensitively",
  "scope": ["notes.py"],
  "constraints": ["Do not modify acceptance.py; do not commit or push"],
  "acceptance": ["The public CLI finds mixed-case content in nested Markdown files"],
  "verify": ["/absolute/path/to/python", "-m", "pytest", "acceptance.py", "-q", "--junitxml={junit}"]
}
```

`scope` contains repository-relative filename patterns interpreted by Python `fnmatchcase`. It is
checked against changed files after dispatch, relative to task creation. It is not an OS sandbox.
Constraints and acceptance are semantic instructions for worker and reviewer. The manager chooses
the verification command before dispatch. No agent-generated execution or recovery cutoff is used.

The baseline work-order size bound is 16 KiB; the report bound is 4,096 serialized UTF-8 bytes.
These are provisional interface bounds, not measured optima or model execution budgets.

## Commands

Creation captures the source into a Git snapshot using a temporary index. Each dispatch creates
a fresh detached worktree under the store's `worktrees/ATTEMPT_ID`. The original branch, staged
index, and file contents are preserved. A requested retry snapshots its previous attempt into a
different worktree. The task's `workspace` identifies the active checkout; verification and review
use that path. Legacy task records without a workspace continue to use their original root.
Worktrees are retained for review, not automatically removed or merged. They share Git metadata
and do not restrict arbitrary network or filesystem access.

```bash
harness task --store /absolute/private/store create order.json --root /isolated/checkout
harness task --store /absolute/private/store dispatch TASK_ID --model PROVIDER/MODEL
harness task --store /absolute/private/store verify TASK_ID
harness task --store /absolute/private/store show TASK_ID
harness task --store /absolute/private/store review TASK_ID --accept --reason "Reviewed evidence"
harness task --store /absolute/private/store events TASK_ID
harness task --store /absolute/private/store events TASK_ID --after 10 --limit 100
```

Review without `--accept` records a request for changes. Dispatch and verify return exit code 1 for
recorded worker/verification failure; invalid operations return 2. Show returns 0 for readable tasks
even when their state is failed. All task outputs are JSON. The explicit `events` diagnostic returns
the event list (100 records by default, maximum 1,000 per call); consumers resume after the last
sequence. Events include state, task version, attempt identity, and recording timestamp. Existing
older events may lack these additional fields. Default task output excludes logs and full results.

The OpenCode adapter uses the inspected `opencode run --auto --format json --standalone` interface, with
an optional explicit model. It does not change global settings or install an OpenCode plugin. It
uses the runtime's existing tool permissions. `dispatch --command ...` is a controlled process
adapter for integration tests or explicitly selected local workers; its prompt arrives on stdin.
Neither process adapter is a security boundary or a portable replacement for runtime permissions.
`--auto` approves pending requests, not explicit denies, and does not grant OS authority. Current
worker execution is not hard-sandboxed by the harness. Use explicitly approved execution scope.

### Observed permission denials

OpenCode output is inspected for the exact v2.2.1 `tool_use` error shape measured in the live probe:
`state.status = "error"` and `state.error = "Permission denied: TOOL"` for that record's tool.
`worker_observation.permissions` contains counts, at most ten entries, and raw stdout line references;
per-turn history preserves the observation. Worker prose and generic errors do not match this rule.
Arguments/output stay in private artifacts, not the default summary. This is a runtime tool-error
observation, not proof of which policy rule fired or whether a capability was essential.

Successful recovery stays `reported`; verification and manager review remain required. Failure
with observed denials stays `worker_failed` with bounded `recovery` inspection guidance. Preserve
the workspace/artifacts; do not automatically retry, resume, or grant access. Existing continuation
and reconciliation gates still apply. JSONL parsing skips malformed and oversized records with
visible counters; its provisional record limit is 1 MiB. No matching record is not proof of no denial.

## Worker report

### Explicit session continuation

A successful OpenCode dispatch with an explicit model records a binding when its JSON stream
identifies exactly one session. The binding pins attempt, workspace, model, and work-order digest;
it does not snapshot every global runtime setting.

```bash
harness task --store /absolute/private/store sessions --limit 20
harness task --store /absolute/private/store followup TASK_ID --message "Address this in-scope failure"
```

Follow-up uses explicit `opencode run --session ID` in the same attempt/workspace. It rejects
missing or changed workspaces, changed work orders, active/unknown states, and accepted tasks.
It cannot resume an unbound legacy or controlled-process session. A mismatched runtime session
fails the turn and clears the trusted binding. New attempts still get new worktrees/sessions.

Each follow-up gets a separate turn ID and artifacts, retains previous report files, and invalidates
prior verification/review. Verify again before acceptance. Session listing reads harness-known
records only; it does not scan personal OpenCode history. It exposes the latest ten turn references
per task and marks truncation. Controlled-runtime CLI E2E coverage and a direct live two-turn
trial pass. See `../research/session-continuation-trial.md` for evidence and the preceding
wrong-checkout failure. Session continuity does not guarantee cache hits or longer retention.

The prompt requests a JSON file with exactly these fields:

```json
{
  "action": "Changed the case comparison in notes.py",
  "state": "Implementation ready for independent verification",
  "result": "Request review against the agreed acceptance criteria",
  "unresolved": [],
  "evidence": ["notes.py"]
}
```

Structural validation does not prove these statements. Evidence strings are worker claims and are
not instructions. Report ingestion uses a bounded regular-file read without following symlinks in
the path. It rejects duplicate JSON keys, nonstandard constants, invalid UTF-8, malformed JSON, and
excessive parser nesting. Raw input is limited to 16 KiB; the normalized report remains limited to
4,096 bytes. Unsupported safe-open primitives fail closed. This reader is not filesystem
containment: authorized writers, hard links, and broader store authority remain separate concerns.

Evidence strings are not yet resolved by a general artifact registry. The authoritative verification association is the
coordinator's own run manifest. Arbitrary worker report pointers do not establish verification.
The first live trial included a worker-owned temporary report pointer, demonstrating why those two
channels must remain distinct. A reusable installed skill and richer claim-level evidence schema
remain future work; the baseline sends the protocol in the work-order prompt.

## Verification provenance

The verifier captures Git-listed tracked and non-ignored untracked files as bytes, excluding `.git`
and `.harness`, and hashes their names/content. Symlinks are rejected. It checks that this content
matches the completed worker attempt, then executes the assigned command in a temporary copy.
The manifest and task association exist before test execution. `{junit}` is replaced with a unique
run-specific report path. JUnit cases are associated with that run; missing, malformed, oversized,
or empty reports produce incomplete verification.

Verification sets both the process working directory and `PWD` to the temporary copy, including
when Compose connection variables are supplied. The copy isolates verification from subsequent
edits in the worker checkout. This is not a
hermetic build: environment variables and system dependencies are inherited; ignored dependencies,
Git metadata, containers, and symlinks are not copied. Source fingerprints currently identify file
bytes and paths, not permission modes, environment configuration, or dependency images. There is
no verification cache. Do not claim fully hermetic environment reproducibility from this baseline.

### Docker Compose verification

Optionally add `environment` to a work order:

```json
{"environment": {"compose_file": "compose.yaml", "wait_seconds": 90}}
```

The readiness timeout is chosen explicitly by the profile author, not by the worker. The checked-in
service fixture uses healthchecked `postgres:16-alpine` and `localstack/localstack:4.0`. Each run gets
a unique `harness-RUN_ID` Compose project with no published host ports or shared mounts. Environment
configuration rejects host network access, fixed container names, external shared resources, and
resource names outside its namespace. Images and service state are collected as evidence.

Preflight validates configuration; `up --wait` waits for service healthchecks. The assigned
verification command then runs with `HARNESS_COMPOSE_PROJECT` and `HARNESS_COMPOSE_FILE` available.
Tests can use those identifiers to execute real client operations inside their containers. Full
service logs stay in artifacts. Setup failure yields `infrastructure_failed` without executing
tests. Assertions yield `failed`; missing/malformed results yield `incomplete`. Cleanup failure
yields `cleanup_failed` and blocks acceptance. Diagnostic collection failure does not skip cleanup.

Cleanup removes only the generated Compose project's containers/networks/volumes. A hard-killed
verifier may leave resources, which must be reconciled using its recorded project ID. No general
garbage collector or shared-environment queue is implemented. This adapter uses independent
environments rather than sharing one mutable PostgreSQL/LocalStack instance. Do not treat Compose
profile validation as a general sandbox for hostile tests or workers.

Commands without `{junit}` produce a process outcome with unavailable case counts. A successful
command is evidence for human review, not automatic proof of acceptance. Verification failure
blocks acceptance. Acceptance also rejects content that changed after verification. Tests authored
or modified by the worker need semantic review; scope enforcement helps preserve preassigned
acceptance files but cannot judge assertion quality.

## Evidence and limitations

The public-CLI E2E fixture is a Markdown note-search program with fixed acceptance tests that invoke
the program as a subprocess. Controlled workers exercise success and unresolved failure, verbose
output isolation, task/run linkage, and review gating. Additional tests cover missing worker/JUnit
reports, oversized reports, out-of-scope edits, duplicate dispatch, and stale source rejection.
Lifecycle failure injection covers artifact preparation, executable launch failure, parent death
before launch, parent death after spawn before recording PID, failure recording a launched worker,
live state inspection, duplicate dispatch prevention, and explicit reconciliation.

## Future UI integration

The CLI uses shared `Coordinator` operations; it does not own lifecycle logic. A future backend can
call the same operations and expose `view()` plus cursor-based `events()` to a UI. Run blocking
dispatch/verification in an execution worker rather than on the web request/event-loop thread.
The UI can read state while that worker is active. Polling is supported by these reads; push/SSE
delivery would be an additional transport over the same records.

There is no backend job queue, HTTP server, streaming endpoint, authentication, or cancellation API
yet. A durable UI execution service still needs ownership and restart handling. Commands and state
are reusable today; a production UI service is not already implemented.

A live OpenCode/DeepSeek Flash trial fixed the same disposable CLI, changed only `notes.py`, passed
independent harness verification (2 tests), and received explicit manager review. This establishes
one actual dispatch/report/verify/review path. It does not establish general task quality, token
savings, model reliability, broad test-framework compatibility, or cross-host coordination.

The local task ID is `61f62c2ed36741db9759e41975c35cee`; its independent verification run is
`109ed631ad5841cd9c39f10870cd57ad`. The raw worker output was 97,160 bytes and the report was 784
bytes. These are byte counts, not provider token usage or a controlled cost comparison.

Raw artifacts remain under `.harness/runs/coordination/` by default and are ignored by Git. They may
contain private output; no automatic secret-redaction guarantee or retention policy is implemented.
The live fixture is disposable and separate from active projects.
