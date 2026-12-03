# Coordination observability: evidence, events, and views

Status: Discussion draft. Documents current storage and proposes a common event boundary;
does not authorize schema migration or a separate logging service.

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

Should denial observations be promoted into the existing event ledger now, using a minimal
compatible payload extension, before adding more runtime observers? This keeps one event channel
without requiring a new service or a redesign of raw artifact storage.

Related: `permission-denial-recovery.md`, `agent-coordination-architecture.md`, and
`../specs/coordination-v1.md`.
