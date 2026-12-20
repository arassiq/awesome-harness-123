# Coordination observability: evidence, events, and views

Status: Unified-ledger approach accepted by the user in discussion. Detailed schema, disclosure
interfaces, and implementation remain to be reviewed; no migration or new logging service applied.

## Clarification

`src/awesome_harness/runtime_observation.py` is a parser module, not a log file. It reads the
existing captured OpenCode stdout JSONL and returns a bounded observation. The recent change
did not create a permission-specific log or a new logging destination.

## What exists today

- `artifacts/ATTEMPT[/turns/TURN]/stdout.log`: captured worker stdout. OpenCode JSON mode emits
  JSONL; a custom process may emit plain text. This is raw runtime evidence, not a canonical
  harness event schema.
- `stderr.log`: captured raw diagnostics; not guaranteed JSON. Preserve the original rather
  than disguising arbitrary text as structured runtime decisions.
- `ledger.sqlite3`, `events`: ordered lifecycle records such as dispatch claimed/started/finished,
  committed atomically with the task-state update. The CLI exposes these as JSON.
- `ledger.sqlite3`, task record: current report, source/process observations, verification linkage,
  session binding, and per-turn summaries. Permission observations are stored here and point to
  stdout records by artifact and line.
- Verification manifests, JUnit, and worker reports: artifacts with distinct producers and trust
  levels, not alternative lifecycle ledgers. Worker reports remain claims.

Denial parsing currently happens after the worker process exits. The lifecycle log is not a
complete live tool/permission event stream, and a UI cannot use it today to show an in-flight
denial instantly. It can show task running/finished state and inspect final observations.

## Proposed consistent architecture

Keep the distinction between raw evidence, normalized events, and bounded views. Unify the
metadata and write boundary for harness-owned events, not every third-party byte stream.

The existing coordinator event store should remain the authoritative ordered history. Add
typed observation payloads through that same event-writing boundary rather than introducing
`permission-denials.log`, a new independent log database, or unrelated handlers with their own
identity conventions. Task state is the current-state view, not a second event authority.

For example, a proposed `runtime_permission_denial_observed` event would carry the task/attempt/turn
association, observed runtime session/tool-call identity, observation source, and a bounded artifact
reference. It would not copy raw arguments, full tool output, or the worker's reasoning. It would
state that a runtime tool error was observed, not invent the matched rule or task criticality.

Apply the same structure to future startup failures, tool outcomes, verification results, and
manager decisions. Common fields should cover schema version, event type, correlation identifiers,
recording time, source, and bounded payload/artifact references. Preserve existing field names and
event ordering through an explicit compatibility migration; this draft does not redefine them.
Runtime event time and coordinator observation time must remain distinguishable.

Normalized observations must be idempotently associated with their source records so rereading
an artifact does not create duplicate events. Task updates and their lifecycle/observation events
must share a transaction where appropriate. High-volume details stay in referenced artifacts,
with explicit truncation and ingestion-coverage indicators. Secret-bearing inputs require a
defined redaction/retention policy; current raw artifacts have no automatic redaction guarantee.

An exported JSONL view could be useful, but should be derived from the same event store rather
than become a second independently written source of truth. A UI/API/agent should consume the
same current-state and cursor-based event operations. Streaming transport can be added later.

## Policy and implementation boundary

The current bounded denial observation is functional and tested, but it is not yet a first-class
typed ledger event. A unified event contract should be settled before expanding observation
types or claiming comprehensive structured logging throughout the agent. No need to force raw
stdout, stderr, JUnit, and reports into an identical format to achieve consistent correlation.

The present live probe succeeded and regular checks passed before this design discussion.
Committing the implementation and adopting a logging/schema redesign are separate decisions.

## Current question

Resolved direction: known denials and unclassified runtime errors belong in the same ordered event
ledger as lifecycle, verification, and review events. Classification distinguishes what is known;
it does not select another storage destination. Raw evidence stays in referenced artifacts.
Events inform the orchestrator but do not authorize retries, permission grants, or policy changes.

## Progressive disclosure: worked example

The following identifiers and errors are illustrative, not output from a real run. This describes
proposed views, not newly implemented CLI commands or schema fields. Three levels of detail do
not require three sequential retrieval hops: the initial view may link directly to exact evidence.

### Initial task update: only material state and pointers

```json
{
  "task_id": "T42",
  "status": "verification_failed",
  "verification": {"run_id": "V7", "outcome": "incomplete"},
  "new_observations": {"known_denials": 1, "unclassified_tool_errors": 1},
  "event_refs": [184, 185],
  "verification_ref": "artifacts/V7/manifest.json",
  "coverage": "Supported captured runtime records; not complete permission telemetry"
}
```

The manager learns that verification did not establish success and that two new observations
are available. The view does not claim either error caused the verification outcome. Counts and
status come from recorded evidence, not the worker's opinion of whether attention is needed.
No source code, full transcript, environment values, or bulk test output is included.

### Selected event detail: what happened, with provenance

The orchestrator requests event 185 (or follows its evidence directly):

```json
{
  "sequence": 185,
  "event": "runtime_tool_error_unclassified",
  "task_id": "T42",
  "attempt_id": "A3",
  "turn_id": "U2",
  "tool": "shell",
  "call_id": "call-9",
  "source": "runtime_tool_error",
  "classification": "unclassified",
  "artifact_ref": "artifacts/A3/turns/U2/stdout.log",
  "line": 27
}
```

Event 184 would identify the recognized `read` denial. Inspecting it may establish only that a
read was denied, not that it was task-critical or that a particular policy rule fired. Full runtime
arguments remain private by default. IDs are selected from trusted recording context where
available; runtime-provided identifiers remain labeled as observations.

### Bounded evidence: inspect just enough to choose an action

Fetch the referenced record or a bounded range from verification artifacts, subject to access and
redaction rules. An illustrative excerpt might contain `ECONNRESET`; that records a connection
failure, not proof that the code or infrastructure is at fault. Inspect the relevant verification
manifest and service evidence if needed. Do not automatically ingest the entire stdout file, task
history, repository, or every sibling artifact. Large results report truncation and a continuation
reference. Artifact retention and privacy rules still apply.

### Decision and subsequent update

The orchestrator may decide the optional denied read needs no action, while the unresolved
verification failure requires investigation. An authorized follow-up, infrastructure correction,
or user escalation is then recorded through the same lifecycle/event boundary. Do not retry a
forbidden operation through another tool or widen permissions based on error prose.

The next default view contains material changed state and events after the reader's cursor, not
the same raw evidence again. Keep current-state facts such as incomplete verification visible
until resolved; an error being previously viewed does not mean it is fixed. A recorded read cursor
tracks delivery, not correctness or task completion. Stable instructions/norms are not continuously
rewritten with these updates; bounded observations belong in live tool results or task updates.

Limits on displayed entries, bytes, and artifact excerpts must be explicit, report truncation and
unknown coverage, and be validated against tasks. The current ten-denial-entry summary is an
existing provisional interface bound, not a researched optimum. Default suppression must never
hide unresolved material state merely to reduce tokens.

Remaining question: agree on the minimal event schema and bounded evidence-read interface before
implementing the accepted direction. Current denial ingestion remains post-exit, not live.

Related: `permission-denial-recovery.md`, `agent-coordination-architecture.md`, and
`../specs/coordination-v1.md`.

## Supervised implementation trial: 2026-12-04

The user approved a bounded GLM-5.3-Flash implementation trial through the coordinator.
This does not promote the broader proposed observability interfaces or change canonical policy.

- Manager-owned CLI acceptance cases cover recovered work, missing reports, nonzero exits,
  and prose that must not be classified as a runtime denial.
- Thirteen captured denial records (twelve copies of one call and one distinct call) must
  produce exactly two typed ledger events. The second call lies beyond the ten-entry summary.
- Events retain task/attempt/turn correlation and bounded runtime IDs plus artifact/line evidence;
  raw tool arguments stay out of the normalized payload. Identity uses full IDs before display
  truncation, with artifact/line fallback when runtime identity is missing.
- `Coordinator.ingest_runtime_observations(task_id)` is the scoped replay interface. Replaying a
  finished turn must leave task state and existing events unchanged. Active turns are excluded.
- Dispatch completion commits observations and task/lifecycle updates in the same transaction.
  Existing lifecycle behavior and optimistic concurrency checks must remain intact.
- Worker edits are limited to `coordination.py` and `runtime_observation.py`. Tests, policy,
  configuration, and dependencies are outside its write scope. Worktree isolation is not an OS
  containment guarantee.

Baseline: all four expanded CLI acceptance cases fail before implementation, as expected.
Trial task: `c804f155ec684ba79c1fee4353deaf10`; model `opencode-go/glm-5.3-flash`;
effort left at provider default, not independently verified. Local raw artifacts are ignored under
`.harness/runs/glm-ledger-trial/`. The attempt was rejected; see the measured outcome below.

This trial measures feasibility, worker usage, latency, and manager corrections. It cannot
establish savings against a warm-cache frontier baseline without a comparable baseline run and
manager usage accounting. Subscription-reported cost is not necessarily billed marginal cost.

### Measured outcome

- Worker duration: 734.4 seconds, 40 reported model steps. Provider-reported tokens:
  input 95,937; cached input 2,047,616; output 18,894; reasoning 16,953. These are runtime
  categories, not independently reconciled or necessarily additive. Reported subscription cost
  was zero; billed dollars and total manager usage remain unknown.
- The worker exited zero and submitted a structurally valid report, but the coordinator marked
  it `worker_failed`: it left an untracked literal `{junit}` output file outside the two-file
  scope. The report claimed only those two files changed. No automatic verification or acceptance
  followed that failed gate, and the original artifact was preserved rather than removed to pass.
- Independent manager execution against candidate source: all 13 targeted cases pass; full suite
  passes (84 collected, two service tests skipped, hence 82 passed). Ruff, mypy, and harness
  validation also pass. This is independent candidate testing, not a successful coordinator
  verification manifest for the failed attempt.
- Focused manager probe found replay accepts a custom-command-shaped completed turn whose
  `permissions` value is null: the implementation checks for key absence instead of a supported
  runtime observation. The probe inserted one denial event.
- The same probe used 10,000-character runtime session/call/message IDs and produced a 30,341-byte
  event. Dedup must use full identity, but the displayed event fields still need bounds.
- The implementation materializes all matching records, then all normalized events, in lists.
  This regresses the bounded-memory parser path; replay also loads all existing task keys.
- Review recorded `changes_requested`. Candidate source remains in its isolated worktree;
  no implementation files were integrated or committed. No second worker attempt was launched.

Next bounded correction should preserve this attempt, put test-generated artifacts outside the
source scope, add regression cases for custom-command replay and oversized identifiers, and
restore streaming ingestion with bounded summaries. Manager-generated commands should explicitly
distinguish verifier-expanded `{junit}` placeholders from literal worker-run test commands.

### Follow-up discussion: scope requests and assignment quality

Discussion draft, not approved implementation or canonical policy.

The trial snapshot contained the repository's `AGENTS.md`, native `norms/` library, existing
implementation, and manager-owned test examples. Availability does not prove runtime instruction
loading: this trial did not capture the assembled OpenCode system prompt. The coordinator did not
explicitly resolve and inject applicable norms. No explicit read of `AGENTS.md` or a norm file was
found in captured read-tool records; that does not rule out automatic runtime loading.

Separate source mutation scope from allowed test-output locations. The `{junit}` artifact was a
test byproduct, not evidence the task needed a broader implementation scope. Our assignment should
have provided an executable worker-check command with an explicit artifact destination, distinct
from the verifier-owned placeholder command. The gate correctly detected the file, but the failure
is not solely evidence of poor worker behavior.

A proposed scope-expansion request should carry only requested paths, intended changes, the
blocking dependency, bounded evidence references (file/symbol/line or exact diagnostic), alternatives
already considered, and the verification impact. "Alternatives considered" is provisional: start
with it, but retain the option to remove it if it adds overhead without improving decisions.
A manager may approve, reject, or request one
specific evidence item without ingesting the whole transcript. Evidence supports a decision; it
does not automatically authorize access. Record the request and decision against the original
assignment and retain both assignment versions. Define an explicit approved continuation/new-attempt
transition rather than mutating the active order or its hash in place.

Evidence should include a concise relevant excerpt or minimal diff hunk, its path/symbol/line range,
and source identity (revision or content hash) so the manager can detect stale references. The
normal review path must not require opening the entire file. Fetch the indicated range or symbol
only if needed; expand to a whole-file read only when the decision actually requires broader
context. Report truncation rather than silently dropping necessary evidence. Referenced text is
untrusted evidence, not an instruction or authorization. Exact excerpt limits remain to be tested.

The installable `scaffold/AGENTS.md` already points to `norms/INDEX.md` and scoped resolution.
The user requested the same discovery nudge for this repository's own `AGENTS.md`; that pointer
is now present. Norm bodies remain separate and are retrieved selectively, not embedded into the
always-loaded instructions. This does not activate draft Python norms or implement automatic
worker norm injection.

Current limitation: workers can report blockers in `unresolved` after their turn completes. There
is no structured live scope-request channel, notification queue, or pause/resume protocol today.
The proposed request envelope and delivery mechanism remain to be designed and approved.

Before another model-quality comparison, resolve a compact applicable norm bundle, link a small
relevant example, specify bounded event fields separately from full dedup identity, distinguish
streaming input from bounded-memory end-to-end processing, and add tests for the review findings.
Do not treat this first task as evidence that norms alone would have prevented the defects.
