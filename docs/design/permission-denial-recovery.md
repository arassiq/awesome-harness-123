# Permission denial and worker recovery

Status: Bounded runtime-denial observation and failed-run guidance implemented. Broader recovery
contract remains a discussion draft. No new lifecycle states, automatic retries, or permission grants.

## Runtime setting versus model behavior

The installed OpenCode v2.2.1 exposes `run --auto` without selecting a particular model. Approval
is a runtime permission mechanism, not a capability requiring a specific model. Agent-specific
rules can differ, and models can differ in tool competence or recovery behavior. This is not
evidence that every provider/tool combination has been tested.

Source: [OpenCode permissions](https://opencode.ai/docs/permissions/), plus locally inspected
`opencode run --help`. Configured denies remain meaningful; auto-approval is not an OS sandbox.

## Do not equate tool denial with task failure

A denied operation may be incidental, or it may prevent the required task. It may be surfaced as
a recoverable tool error, a pending approval, or a terminal runtime failure. The precise installed
runtime event/error behavior must be exercised. A configured `.env` denial followed by permitted
work has now been observed live; unanswered asks and OS-denied tools remain untested here.

The worker may choose a genuinely permitted alternative that respects the same boundary, such as
using its approved scratch directory instead of writing a temporary file into the manager checkout.
It must not achieve a forbidden operation through another tool, disguise the request, or widen its
own permissions. A repeated identical denied operation is not a useful automatic retry without a
material change in its prerequisites.

## Proposed recovery contract

1. Capture an observed permission decision or tool/OS failure, correlated to task, attempt, turn,
   session, and tool-call/request identity where available. Record the action, sanitized target,
   decision source, and profile identity. Do not infer a specific denial solely from worker prose
   or generic stderr text. If the layer is ambiguous, keep it unknown.
2. Distinguish a tool denial from a process exit and from an unanswered approval request. An
   incidental denial does not automatically stop the entire task or invalidate an otherwise valid
   result; independent verification still determines what was actually accomplished.
3. If a required capability is unavailable, preserve edits, reports, logs, and the session reference.
   Present a bounded escalation: blocked objective, observed denial, why the capability is needed,
   and any permitted alternative already investigated. Keep the worker's necessity claim separate
   from the observed denial.
4. Proposed manager-facing outcome: `blocked_capability`, distinct from assertion failure or
   unknown process ownership. Treat it as incomplete work, not acceptance. This state is not yet
   in the implementation. Receiving an escalation does not establish that the process stopped.
5. The manager/user may reject the requested capability, revise the task, correct an approved
   environment setup, or approve a new profile. Existing external authority still governs.
   Keep a pinned profile unchanged within an attempt; profile expansion starts a new attempt with
   explicit provenance. Same-session continuation is only appropriate when its existing binding
   and unchanged-profile conditions actually hold. Do not promise session reuse after every failure.

Pending approval should be observable directly rather than discovered through an invented idle
timeout. Before launching unattended work, preflight the effective agent/profile for unexpected
`ask` decisions. Event subscriptions or an adapter may be needed; the current CLI usage parser
extracts session/step usage and supported tool-error observations, not a full permission-event protocol.

## Implemented bounded slice (2026-12-03)

The live Coordinator probe observed a JSON `tool_use` record with `part.tool = "read"`,
`part.state.status = "error"`, and `part.state.error = "Permission denied: read"`. The model then
read the permitted note, wrote its report, and passed independent source-integrity verification.
This demonstrates that this denial can be model-visible without halting the run.

`runtime_observation.permission_observation` recognizes only this exact tool-error pattern, not
denial wording in assistant text or successful tool output. It records a count and at most ten
entries with tool/call/message/session identity and stdout artifact/line references. Raw tool
arguments and output are not copied into the default observation. Per-turn history retains it.

A failed worker with these observations remains `worker_failed` and receives `recovery.reason =
worker_failed_with_observed_denials` plus inspection guidance. We do not infer that the denial
caused the failure or label it a proven missing capability. A recovered worker remains `reported`
and must still pass independent verification and review. No retry or permission change is made.

Malformed/nonobject/oversized runtime records are skipped with visible counters. The provisional
JSONL record parser bound is 1 MiB (not an execution budget); malformed nesting is contained.
Observation coverage is explicit: no supported denial record is not proof that no denial happened.

Tests exercise recovered, missing-report, and nonzero-exit paths through the public CLI, as well as
prose-only false positives, source preservation, raw artifact linkage, no automatic second launch,
review gating, bounded summaries, and malformed streams.

## Current limitations

Dispatch currently maps nonzero process exits and invalid/missing reports to `worker_failed`.
Supported tool-error observations accompany failure, but do not reliably classify every permission
layer or establish task criticality. Dedicated resume-after-failure and live approval waiting remain
unfinished. Captured JSONL is not a cryptographically authenticated policy-decision stream.
Unknown/active process ownership still requires existing reconciliation, not blind redispatch.
Failure may occur before a report or trusted session binding exists; observations must not fabricate
either one. Supervisor-owned artifacts are important precisely because a blocked worker may be
unable to write its own final report.

## First behavioral experiment

In a disposable, explicitly approved environment, exercise one allowed action, one configured
denial, one unanswered `ask`, and one OS-denied action. Test both a recoverable incidental denial
and a task-critical denial. Observe actual events and process behavior, then implement the smallest
adapter that can classify them without parsing speculative prose. Repeat with the intended worker
models to assess behavior, while keeping policy enforcement independent of those models.

Acceptance: no silent hang, no acceptance of incomplete work, no lost edits, no automatic grant,
no duplicate live worker, and clear references for a manager decision. A supervisor deadline, if
needed for a test/run, is explicit operator configuration rather than an agent-invented retry budget.

Related: `filesystem-enforcement.md`, `worker-report-boundary.md`, and
`../research/opencode-approval-controls.md`.
