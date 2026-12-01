# Agent coordination architecture

Status: Working design. The user authorized the first implementation slice; broader architecture
and unselected policies remain discussion proposals.
Research basis: `docs/research/agent-coordination-context.md`

## How to use this document

This document mirrors the architecture proposals discussed in chat so the user can take paper notes,
write questions separately, and return to chat for explanations. It should be updated as questions
are resolved and conclusions change.

Proposed ideas remain proposals until the user explicitly accepts them. Accepted decisions should
eventually be promoted into an appropriate specification or decision record rather than inferred
from this discussion draft.

## Architecture decision 1: communication topology

### Proposed direction

Use a hub-and-spoke system built around shared state rather than direct free-form agent chat.

```text
                         User
                           |
                           v
                Frontier orchestrator
                Expensive semantic judgment
                           |
                    bounded work order
                           v
              Deterministic coordinator
        Task state, routing, budgets, escalation
                 |                    ^
          work order             bounded report
                 v                    |
          Runtime adapter        Runtime adapter
                 |                    ^
                 v                    |
             Small worker agents
                 |
        code, tests, tools, Git
                 |
                 v
       Evidence and artifact store
```

The important separation is:

- The **coordinator** is ordinary deterministic software. It is always available and cheap.
- The **frontier orchestrator** is the expensive model. It is invoked only when semantic judgment
  is needed.
- Workers publish bounded state to the coordinator. They do not automatically write into the
  frontier model's context.

### Shared objects

Workers would publish structured state rather than exchange free-form messages:

```text
WorkOrder
    Manager to worker

WorkerReport
    Worker's action, grounded state, and result

HarnessObservation
    Git state, verification results, loop signals, and stale evidence

EvidenceArtifact
    Diff, file, test report, log, commit, or generated artifact

TaskState
    Latest accepted operational state
```

The coordinator retains a complete event history for observability while exposing only the latest
materialized state to models:

```text
Append-only event history
    Useful for debugging and evaluation
             |
             v
Latest task projection
    Used for agent context
```

This prevents the frontier orchestrator from rereading old progress updates, superseded reports,
worker transcripts, repeated test output, and unchanged task state.

### Frontier invocation boundary

The coordinator should handle ordinary state transitions without a frontier-model call:

```text
assigned -> running
running -> verification_failed
running -> review_ready
blocked -> dependency_resolved
```

The frontier orchestrator becomes involved for conditions such as:

- architectural decisions;
- conflicting requirements;
- contradictory worker reports;
- failed bounded recovery attempts;
- high-risk changes;
- acceptance of review-ready work;
- a user-facing explanation or choice.

A worker saying that it needs attention should not automatically invoke the frontier model. The
coordinator should combine the request with observable facts and configured escalation rules.

### Worker-to-worker dependencies

If Worker B needs an output from Worker A, it should declare a dependency rather than start an
unbounded conversation:

```text
Task B blocked_by Task A
Required artifact: api-contract-v2
```

After Worker A publishes the artifact, the coordinator makes it available to Worker B:

```text
Worker A -> shared artifact or state -> Worker B
```

Worker B receives the accepted artifact or interface instead of Worker A's complete reasoning
process.

### Proposed architectural layers

```text
1. Canonical contracts
   Work orders, reports, observations, evidence, and task state

2. Coordination core
   State machine, sequence handling, dependencies, budgets, and escalation

3. Evidence plane
   Test artifacts, diffs, logs, file identities, and repository index

4. Context compiler
   Selects the minimum current state needed for one model invocation

5. Runtime adapters
   OpenCode, Codex, Superset, and future harness integrations

6. Portable agent skill
   Teaches workers how to execute and report through the contracts

7. Evaluation layer
   Measures correctness, context cost, evidence retrieval, and stale-state handling
```

### Current recommendation

For version one, prohibit direct free-form worker-to-worker communication. Require workers to
communicate through bounded shared state, explicit dependencies, and evidence artifacts.

This is intended to provide a controlled baseline, make context cost measurable, and reduce the
chance that incorrect worker reasoning propagates across the team. It remains a proposal until the
user accepts or revises it.

### Current discussion question

Should version one prohibit direct free-form worker-to-worker communication and require all worker
coordination to pass through bounded shared state, dependencies, and evidence artifacts?

## Walkthrough: collaboration through shared state

Status: Proposed clarification, 2026-11-17. The topology decision remains open.

### Example: API producer and consumer

Suppose Worker A implements an order endpoint and Worker B implements its client.

The manager first assigns an agreed interface and bounded work orders. Worker A owns the endpoint;
Worker B owns the client. Both receive the same versioned interface reference and their own
acceptance criteria.

1. Worker A publishes the endpoint artifact, its content identity, and a verification record.
2. The coordinator validates the report shape, artifact identity, and required verification fields.
3. If the work order permits consuming this artifact after those checks, the coordinator marks the
   dependency available and delivers its reference to Worker B.
4. Worker B reads the exact interface and relevant current source, implements the client, and runs
   the assigned checks.
5. Each worker reports its action, grounded state, and result. The manager receives the bounded
   reports when integration or acceptance requires judgment.

If Worker B finds a mismatch, it can publish a bounded clarification request containing the expected
interface, observed mismatch, evidence, proposed resolution, and requested decision. The coordinator
routes an in-scope clarification to Worker A. Changing the agreed interface or resolving conflicting
requirements may require the manager or user, depending on the original authority boundary.

Routing through the coordinator does not prohibit workers from asking each other questions. The
proposed restriction concerns uncontrolled free-form conversations and automatic propagation of
their histories. A structured clarification can still contain a short natural-language explanation.

### Deterministic checks and semantic judgment

The coordinator can establish that an artifact exists, matches a content digest, has a fresh
sequence, and has a recorded passing verification run. Those facts do not establish that the
implementation is correct or that the artifact is appropriate for another task.

The manager or user defines in advance which checks allow a dependency to be released automatically
and which require review. Publication, mechanical validation, and semantic acceptance are separate
states. A published artifact is not implicitly accepted.

A worker request should also remain visible even if it has no failed-test evidence. Conflicting
requirements, missing authority, or unknown external facts may be legitimate blockers without a
machine-detectable failure. The coordinator can validate and queue such requests; it should not
silently discard them because a deterministic loop detector did not fire.

### Context and cache implications

The coordinator can route artifacts and record progress without invoking a model. Reading an
artifact still consumes tokens in the receiving worker. Savings depend on exposing only relevant
content and avoiding repeated reads of unchanged artifacts.

A latest-state projection is a selection rule for the next model input. It does not mean we can
erase messages already delivered into a runtime's active conversation. Initial adapters may retain
old messages until native context management or an explicit checkpoint boundary replaces them.

Replacing state near the start of every provider request can also invalidate prompt-cache suffixes.
We should keep standing instructions stable, batch material updates, and evaluate append-on-event
delivery against snapshot replacement at explicit context boundaries. Adapter capabilities and
measured total cost determine the mechanism.

### Tradeoffs and initial scope

Shared structured communication improves traceability, enforces output budgets, and makes stale
evidence detectable. It adds schema maintenance, coordination state, failure recovery, and possible
latency. A rigid schema can omit a legitimate clarification; the bounded request mechanism provides
an escape path without requiring a transcript.

The first portable skill can use an existing runtime's messaging and artifact mechanisms. A
standalone scheduler, daemon, cross-host store, full repository index, and automatic model invocation
are separable extensions. The diagram names responsibilities; it does not require seven new
services for an initial implementation.

### Refined decision for discussion

Should version one allow workers to exchange bounded reports, artifact references, and structured
clarification requests through the available coordinator, while requiring manager or user review
for changes beyond their assigned authority?

The recommendation is yes, subject to explicit acceptance. This is more precise than treating all
worker-to-worker communication as prohibited.

## What the deterministic coordinator contains

Status: Proposed responsibility breakdown; implementation and policy remain unaccepted.

The coordinator is ordinary code that applies explicit rules to recorded events. Given the same
recorded state, event, and policy version, it should produce the same transition and routing result.
Models still generate variable outputs and tests can be flaky; determinism describes how the
coordinator handles those observations, not the entire environment.

### 1. Task and assignment records

Track each task's identity, work-order version, assigned worker, target repository/worktree,
acceptance criteria, authority limits, and current status. Keep worker-reported status distinguishable
from mechanically verified state and manager acceptance.

Example: a worker may report `review_ready`; the record still shows a required E2E check failed.
The coordinator preserves that contradiction rather than treating the worker's status as acceptance.

### 2. Message validation and delivery

Validate report structure, required fields, byte budget, sender assignment, task identity, and
sequence. Detect duplicate deliveries and stale reports. Route a valid message to its assigned
recipient and retain delivery/acknowledgment state where the transport supports it.

Structural validation cannot establish whether natural-language claims are true or whether every
claim has adequate evidence. It can require evidence fields and validate their referenced records.

### 3. Task transitions and dependencies

Apply permitted transitions such as assigned to running or running to review-ready. Record required
artifacts and dependencies. Release downstream work only under the release conditions approved in
the work order. Artifact publication, passing checks, and semantic acceptance remain distinct.

### 4. Evidence and verification references

Associate reports with artifact IDs, content digests, repository revisions, and verification-run
records. Check whether an artifact exists and whether its recorded identity matches. Mark changed
or missing evidence visibly stale or unavailable.

The test runner executes commands and creates a verification manifest; the artifact store retains
the full logs and diffs. The coordinator consumes their bounded records. These are separate
responsibilities even if the initial implementation puts them in one process.

### 5. Budgets and escalation rules

Observe steps, time, retries, and reported tokens before selecting execution cutoffs. Do not let
models invent numerical limits. Any enforced limit needs explicit user/resource authorization or a
recorded experimental basis and review. Token totals may be unavailable or estimated depending on
the runtime and must be labeled accordingly. Repeated command/error fingerprints are observable
signals; a response threshold is a separate policy proposal.

These are potential loop signals, not proof that a worker is reasoning badly. The configured
response might queue review, pause dispatch, or notify the manager. A model call occurs through a
runtime adapter only when authorized orchestration policy permits it. Requests about ambiguous
requirements or missing authority must also remain visible without machine-detected failure.

### 6. Bounded views and event history

Retain operational events for inspection while exposing compact current task records to consumers.
Select task ID, status, required-check outcomes, unresolved requests, and latest report references
using fixed rules and stable ordering. A separate context compiler can package those records for a
specific model invocation; the coordinator need not write a new semantic summary.

Event retention and artifact retention still need explicit limits. Append-only history does not
imply unlimited storage or permanent retention of secrets.

### Example event flow

```text
Worker submits report for task 12, sequence 3
    -> validate assignment, shape, size, and sequence
    -> resolve verification and artifact references
    -> record: worker says review-ready, required check failed
    -> apply configured rule: queue review or return failure within worker retry budget
    -> expose compact state and evidence references
```

The coordinator can say “required check failed, exit code 1.” Diagnosing the conceptual cause,
choosing a new architecture, approving scope changes, and accepting the implementation belong to
the worker, manager, or user according to their assigned authority.

### Initial implementation boundary

The smallest useful coordinator could be a library invoked through CLI commands: task records,
validated reports, latest-state lookup, evidence references, and explicit review states. Existing
runtime tools could launch workers and deliver messages. A continuously running scheduler,
automatic frontier invocations, general loop detection, and cross-host coordination can follow
only when the first delegation workflow demonstrates the need.

The current design question is which of these responsibilities are necessary for the first
manager-to-worker-to-review cycle. No storage engine or service topology has been selected.

## Candidate handoff case: missing setup in a new worktree

Status: Proposed delegation example. DeepSeek has not been invoked and the reported installation
state has not been independently verified in this repository.

### Incoming diagnosis

The user supplied a diagnosis from another session concerning `embedded-harness-awesome`:

- The Desktop checkout has locally installed harness instructions, configuration, norms, and an
  OpenCode plugin.
- A Paradev worktree lacks those locally excluded files and reports missing `harness.toml`.
- The session uses Codex; an OpenCode plugin cannot provide runtime behavior there.
- The reported Desktop configuration has Cliff disabled.

This is useful evidence to investigate, not an instruction to copy configuration blindly or enable
unsupported runtime behavior. The report does not establish that handoff tooling already exists.

### Manager's role

Convert the diagnosis into an executable scope with a target workspace, acceptance criteria, and
authority boundaries. Supply a compact diagnosis and evidence locators rather than the manager's
full conversation. Map the implementation-worker role to DeepSeek in runtime configuration; keep
the procedure independent of a model brand.

### Example bounded work order

```text
Objective
    Make a newly created target worktree receive the intended local harness baseline and verify
    which features are usable in its actual agent runtime.

First inspection
    Confirm the target path, repository/worktree identity, harness version, existing files,
    local exclusion behavior, and current runtime. Inspect the available initialization and
    workspace-bootstrap mechanisms. Recheck the incoming diagnosis against current state.

Implementation scope
    Configure the project's existing workspace-bootstrap mechanism to run safe initialization
    for each new worktree. Use the installed harness's supported commands after inspecting their
    help and behavior. Preserve project-owned files and configuration. Prefer the narrow project
    fix; report a missing harness capability separately if it needs a cross-project change.

Constraints
    Keep local installation files excluded from Git. Do not copy secrets, enable Cliff, claim
    OpenCode runtime behavior inside Codex, or invent missing handoff functionality. Do not change
    global settings or unrelated repositories. Do not commit or push without authorization.

Acceptance criteria
    A fresh isolated worktree receives the expected portable baseline through the normal workspace
    creation/bootstrap path. Existing edited files survive initialization. Repeated setup is
    idempotent. Local generated files do not pollute Git status. Runtime capabilities and limitations
    are reported accurately; installation success alone does not prove runtime activation.

Verification
    Exercise the real bootstrap path when available. Otherwise state why it cannot be exercised
    and run the closest public-command integration test in an isolated worktree. Record exact
    commands, exit codes, file identities, preservation/idempotency checks, and artifacts. Use the
    actual available harness status/inspection commands and capture their results.

Escalation
    Return a bounded request if the fix requires a new Codex adapter, a harness-wide feature,
    changes to canonical policy, credentials, or authority beyond the target project. Explain the
    attempted checks, observed limitation, recommended option, and smallest required decision.

Return format
    Action: what changed and where.
    Grounded state: exact verification outcomes with evidence references.
    Result: which acceptance criteria passed, failed, or remain unverified.
    Unresolved items: specific blockers or decisions, only when present.
```

### Why this is a useful boundary

The manager determines scope and acceptance. The worker performs discovery, implementation, and
debugging within that scope. It returns enough evidence for review without requiring the manager to
read the complete repository or worker transcript. The manager may inspect a bootstrap diff and a
fresh-worktree verification artifact before accepting the result.

This case should become an evaluation fixture when the delegation pathway is implemented. Useful
variants include a missing baseline, an existing edited configuration, a wrong runtime assumption,
an unavailable bootstrap hook, and an initialization command that succeeds without activating the
claimed runtime feature.

## Clarifications: task scope, verification identity, and optimization

Status: Discussion explanation; illustrative values below are not selected defaults.

### Task scope and evidence drift

The work order defines what the worker may do and the acceptance criteria. Task state tracks what
has happened; dependencies specify prerequisites. These records help the worker execute its
assignment without giving it permission to redefine scope.

Evidence can be an input (a contract or source file) or an output (a diff or test run). Content
identities detect whether a referenced version changed. They cannot detect every kind of drift:
wrong requirements, misleading evidence, or a conceptually incorrect solution still need acceptance
checks and review. A matching hash proves version identity, not correctness.

### Budgets and escalation

A budget is a configured bound on execution or communication, such as report bytes, repeated failed
attempts, tool steps, elapsed time, or tokens when the runtime exposes reliable accounting. These
are separate limits, not a single model confidence score.

For example, an assigned retry allowance might let a worker fix and rerun a failing scenario before
requesting help. After the allowance is exhausted, the coordinator queues a bounded escalation:
failure identity, attempted fixes, evidence, recommended next move, and the decision needed.
Missing authority can require immediate escalation without exhausting a retry allowance.

Thresholds should initially be explicit work-order configuration. Pause, notification, model
invocation, and cancellation are distinct responses that need their own authority rules. A limit
should not silently terminate work or automatically grant more scope.

### Current-state views

The event history might contain assignment, several attempts, test failures, a fix, and a successful
run. A current-state view selects the latest relevant facts rather than sending every event:

```text
Task 12 | worker A | review-ready
Required check: passed in run-483
Report: sequence 4
Open blocker: none reported
Acceptance: pending review
```

The coordinator derives this view from recorded events. It does not ask a model to repeatedly
summarize the history. Prior failures can remain visible if unresolved or necessary to the current
decision. Older events stay retrievable for audit. This view does not itself remove prior messages
from an already running model conversation.

### Deterministic test-to-run linkage

The verifier creates a unique run ID before executing the test process. It records the task ID,
work-order version, repository identity, source snapshot identity, command, and environment identity
in that run's manifest. It allocates a run-specific output directory and asks the test framework to
write its machine-readable report there, for example via pytest's JUnit option.

The parser attaches each result to `(run_id, test_identifier)` and records the raw report's digest.
Worker reports refer to this existing run ID; workers do not author authoritative pass/fail counts.
The coordinator checks that the run belongs to the assigned task and relevant source snapshot.

Missing or malformed reports are incomplete verification. An earlier run's output must never serve
as a substitute. Test assertion failure, collection error, process timeout, and infrastructure
failure remain distinguishable. A nonzero exit code alone does not identify a failed test.

For stable provenance, use an isolated source snapshot or prohibit edits during verification.
Before/after content checks alone may detect changes but do not prove which bytes a running process
actually read. Test identifiers identify cases within a run, not immutable test behavior across
source revisions.

### Artifact store

The artifact store is the retrievable location for full evidence. Initially it can be ordinary
run-specific directories on disk, not a new service. It keeps test reports, logs, diffs, and
manifests available without embedding them in every message. References need identities, bounded
retrieval, explicit retention, and an unavailable state after deletion. Cross-host access can be a
later requirement.

### Research attribution and remaining work

PACT supplies the action-state-result abstraction and evidence for constraining public messages.
The current design does not reproduce PACT's proxy rewriting of prior assistant turns or its full
experimental setup. Those mechanics are distinct from our proposed event-triggered worker reports
and Cliff lifecycle and cannot be assumed equivalent.

Anthropic's artifact pattern supports persistent outputs and lightweight references. DarkForest
motivates caution about trusting self-reports; its calibrated aggregation has not been adopted.
ACTS and communication-auction research motivate limiting communication, but their trained routing
and bidding mechanisms have not been adopted either.

Our task ledger, authority limits, verification manifests, sequence rules, budgets, and hash-based
freshness checks are engineering proposals. The papers do not validate their combined performance.
Exact schemas, storage, adapters, budget values, recovery behavior, and the first executable E2E
delegation test remain to be designed. This coordination feature is not yet implemented.

### Optimization target

Optimize total cost per correctly accepted task, including worker calls, frontier calls, retries,
evidence retrieval, and cache effects. Also record frontier cost separately because it is the
user's main concern. Add constraints on incorrect acceptance, critical omissions, and task success.

Message bounds, lazy evidence, event-triggered delivery, and current-state selection target token
cost. Grounding, acceptance checks, identity validation, and freshness checks target reliability.
Some mechanisms serve both: reliable evidence can avoid expensive rediscovery, while overly strict
budgets can cause more clarification calls. There is no measured optimal balance yet.

Evaluate a simple prose handoff, a compact structured report, and a structured report with selective
evidence under the same tasks and model assignments. Measure quality and complete token/cost totals
before promoting a more elaborate coordinator.

## Refinement: justified limits and tool access

The user identified a risk in model-invented retry counts, step caps, and execution cutoffs. The
current direction is to collect observations first. Numerical stopping rules remain unselected;
earlier numerical examples in this document are illustrations, not policy. Even recovery limits
need a rationale. Examples of legitimate sources include a user-specified spending cap, a known
provider rate limit, or an evaluated experiment promoted after review. Deterministic enforcement
does not make an arbitrary threshold well founded.

Infrastructure retries and worker recovery are distinct. Retrying a transient HTTP failure may be
governed by a service contract, idempotency, and documented backoff. A worker changing code after a
test failure is a new problem-solving attempt and should not inherit an HTTP retry count.

Tool guidance is also separate from tool permissions. The orchestrator can recommend a task-specific
set of capabilities and explain their purposes, while the worker chooses appropriate calls within
its authority. A worker must have a bounded way to request a missing capability. Missing tools
should be reported as a setup limitation rather than counted as poor worker performance.

The capability registry should describe purpose, inputs, bounded outputs, preconditions, side
effects, and permission requirements. A compact relevant catalog can be exposed first, with full
schemas loaded when needed. Loading every available tool definition into every worker context may
erase the expected savings. Compare unrestricted authorized discovery, fixed capability bundles,
and manager-recommended bundles before choosing a default.

The manager's recommendation cannot expand the user's permissions. A runtime adapter implements
the tool exposure and messaging supported by its runtime; it does not itself decide tool policy.

### Verification linkage clarification

Creating a run ID and recording task ownership before launching tests establishes an explicit
provenance relationship. The run ID may be random; the relationship remains mechanically recorded
and checkable. Determinism means parsing results and validating linkage through fixed rules, not
requiring identical run IDs or test outcomes on every execution. This protocol remains proposed.

### Relationship to Anthropic's Research architecture

The [June 2025 production write-up](https://www.anthropic.com/research/multi-agent-research-system)
describes a user request entering a LeadResearcher, which plans, delegates, and synthesizes. It also
describes a CitationAgent after the research loop. The article does not establish a separate
reasoning client agent that must create the lead researcher.

Our proposed user-facing frontier agent combines conversation, planning, delegation, and review.
It therefore occupies the lead role as well as the user-facing role. This is our architecture
choice, not a demonstrated merger of two required Anthropic agents. Our deterministic coordinator
is an additional software responsibility and should not be confused with the lead model.

The article supports giving workers objectives, output formats, tool/source guidance, and task
boundaries, plus clear tool purposes. Its numerical effort heuristics are specific to that system
and do not establish suitable limits for our models or coding tasks. It also cautions that coding
often has fewer independent parallel tasks than research. Our complete coding workflow still needs
its own evaluation.

## Iteration baseline and meaningful verification

The user prefers building a small system from explicit best guesses and improving it using logs
and outcomes rather than waiting for evidence for every design parameter. Record assumptions,
configuration versions, and reasons so observed failures can be attributed to the baseline that
produced them. A provisional setting is acceptable when labeled and reviewable; an agent should
not silently invent or change stopping rules during execution. Resource ceilings explicitly chosen
by the user remain separate from estimates of how much reasoning a task ought to need.

Capture task completion and acceptance, worker/frontier tokens where available, tool failures,
repeated attempts, escalations, retrieved evidence size, latency, and user corrections. Traces are
diagnostic evidence, not by themselves proof of improvement. Replay specific failures and compare
candidate changes on representative tasks before promoting them.

### E2E acceptance emphasis

The first verification design should exercise meaningful behavior through public entry points and
real component interactions as closely as practical. The manager and user establish acceptance
criteria before the worker implements the task. A worker may propose and add regression tests,
but passing its newly authored tests alone does not establish acceptance.

Prefer existing relevant E2E profiles and review the assertions, fixture fidelity, system boundary,
and changed tests when new coverage is needed. A large test count is not an acceptance metric.
Focused unit tests remain useful for diagnosis and boundary cases; they supplement system evidence.
Do not substitute test creation for demonstrating the requested behavior.

### Broad test support without a universal test interpreter

Separate a framework-independent execution envelope from framework-specific result adapters:

```text
Execution envelope
    Run/task identity, source snapshot, exact command, environment, process outcome, artifact refs

Result adapter
    JUnit, another structured test report, or a defined scenario outcome

Acceptance mapping
    Which observed checks support each agreed criterion, and which remain unverified
```

Test adapters parse recorded outcomes; they do not infer application correctness from arbitrary
logs. A generic command runner can capture exit status and artifacts for unfamiliar frameworks,
but should report unavailable case-level results explicitly. It must not invent test counts or
treat every successful process as sufficient acceptance evidence.

Start with one representative E2E workflow, for example a fresh worktree initialized through the
public setup path, and one supported structured report format. Extend through actual project needs
such as LocalStack-backed API/worker scenarios or browser workflows. Sharing the execution envelope
preserves provenance while avoiding a requirement to understand every test framework up front.

Important verification failures include broken setup, assertions against mocks that bypass the
requested behavior, edited tests that weaken coverage, missing reports, source changes during a
run, and a passing command that does not exercise the assigned acceptance criteria.

## Proposed first build and a future UI

The user wants to build a baseline and exercise it with a disposable OpenCode session on a real
bounded task from another project, with Codex acting as manager. The specific target task and
workspace remain to be selected. Preparation of this discussion does not launch a paid worker.

### First complete slice

1. Codex records an agreed work order and acceptance criteria.
2. The harness dispatches it through an OpenCode adapter into an isolated target checkout.
3. The worker implements the bounded change and submits a structured report.
4. The verifier runs the agreed E2E command against an identified source snapshot and retains
   machine-readable results and artifacts.
5. Codex reads the bounded report and verification record, retrieves selected evidence, and records
   acceptance or a specific follow-up.

Codex can initially invoke the harness CLI from this conversation. A separate Codex session launcher
is not required to demonstrate this workflow. The OpenCode adapter must be based on inspected
installed-runtime capabilities and tested behavior rather than assumed APIs.

Run deterministic public-path tests with a controlled adapter first, including worker failure,
missing reports, stale evidence, and failed verification. Then run the real disposable OpenCode
session. Controlled integration tests do not establish live model performance; both results should
be reported distinctly.

The first task should have small scope, no external publishing requirement, and observable behavior
through a public entry point. Existing relevant acceptance checks should be fixed before worker
execution. Keep an isolated diff for review rather than automatically merging into the other
project. Measure worker/frontier context when available and label missing usage data honestly.

### UI-compatible boundaries

Keep business operations in a runtime-independent application layer. The CLI should parse inputs,
call that layer, and render results. A future local HTTP API should call those same operations;
the UI should not scrape terminal output or edit internal state files directly.

Suggested operations are create/read task, dispatch attempt, submit report, record verification,
read bounded events, retrieve artifacts, and record review. These are candidate contracts, not
final command names. Use versioned structured records and explicit lifecycle/error states.

Keep storage behind a small repository interface. Choose one simple local backend initially, with
schema versioning, migrations, and export of tasks/events/artifact references. Storage swapping is
possible but not free; avoid claiming perfect reversibility. Transient coordination must be shared
across the relevant worktrees without depending on committed working-tree files.

Long operations need explicit attempt/run identities and queryable progress. Persist state before
dispatch, distinguish queued/running/completed/failed/unknown, and avoid duplicate worker launches
when a caller retries. A process restart must not silently mark an orphaned run as successful.
Start with read/poll operations; streaming can later deliver events with stable IDs and cursors.

A UI should be able to display work orders, status, reports, verification results, and selected
evidence, then submit an explicit review action. A displayed or submitted button is not proof an
action completed. Review acceptance and permission to execute a command remain separate concepts.

Do not add a web server or UI framework to version one merely to preserve this option. The useful
investment now is separating operations, persistence, runtime execution, verification, and output
rendering and exercising them through the public CLI.

### Things that would make the UI migration expensive

- embedding orchestration behavior in argparse branches;
- parsing human-readable CLI text as a programmatic interface;
- hiding task state exclusively inside model conversations;
- using local file paths as permanent cross-runtime artifact identities;
- tying every record to one provider's message format;
- keeping the only run state in a blocking terminal process;
- assuming every future caller has unrestricted shell access.

The goal is a replaceable interface over the same tested operations, not speculative abstractions
for every possible future backend.

## Implemented lifecycle refinement and learning walkthrough

The user prioritized explicit OpenCode session binding and chunk-by-chunk code learning. The
coordinator now exposes `followup` and harness-known `sessions`, pinning attempt/workspace/model
and work-order digest. It retains per-turn artifacts and invalidates verification on follow-up.
Controlled-runtime CLI E2E proves routing; a direct live two-turn trial also passed independent
verification after both turns. See `../research/session-continuation-trial.md` for the preceding
wrong-checkout failure, correction, and remaining isolation limits. Older
unbound session IDs are listed as legacy observations, not automatically trusted for continuation.

An Agent Skill teaches a workflow; it does not override filesystem permissions or approval rules.
The prior rejection concerned broad private runtime-directory access, not a universal prohibition
on OpenCode. Do not disguise denied access as a skill, wrapper, or alternate transport. A future
service boundary requires its own explicit authority and review. No permissions were broadened.

For the walkthrough, start with constructor/storage initialization, then transactions, task
creation, workspaces, dispatch, follow-up binding, verification, and review. Explain a small code
chunk line by line and its purpose, discuss one understanding question, then continue after the
user's response. This is an outline for pacing, not a questionnaire to send all at once.

Dispatch now prepares artifacts before atomically claiming `starting`, then uses `Popen` to observe
process creation and records `running`. Caught interruptions become `unknown` when recording is
possible. Hard parent death can leave a starting/running record. All unresolved dispatch states
block automatic relaunch. The explicit `recover --confirm-stopped --reason` operation records an
operator's reconciliation before returning to changes-requested; it does not infer safety from a
PID or stop processes. See the v1 specification for exact commands and limitations. The earlier
atomicity review describes the original gap and should be read as historical context.

Lifecycle events now contain task version, attempt, status, timestamp, and a sequence cursor.
The existing core methods can support a future UI service: execute long operations in background
workers and read current state or incremental events separately. Rendering and transport should
not duplicate lifecycle logic. Job scheduling, restart ownership, push delivery, and cancellation
remain further backend work, not features of the CLI alone.

The user requested an implementation review through one question at a time. Ask one concrete
question, discuss their answer and any confusion, and only then proceed to the next concept.
Use current code and small task/attempt/run examples; do not present a whole questionnaire at once.

## Agreed boundary: execution evidence and improvement diagnoses

The user explicitly agreed to keep observations separate from interpretations. Execution should
continue under approved work orders and configuration; speculative diagnoses must not silently
change runtime rules or enter worker context.

Record observations such as escalation requested, scope expansion approved, worker resumed, and
verification failed. These establish a sequence, not the cause of failure. Separately attach a
reviewable interpretation with author, evidence references, and its provisional or accepted status.
Revising that interpretation must preserve the original observations and earlier assessments.

Escalation counts and approval decisions are useful signals. Approval is a judgment, not proof that
the requested change was necessary. Subsequent verification outcomes likewise do not establish
whether a scope expansion resolved the underlying issue. Possible diagnoses include an inaccurate
worker request, unclear scope, missing capabilities, infrastructure failure, or implementation error.

Workers should receive current approved instructions and only task-relevant evidence. The broader
diagnostic history belongs in the improvement/review workflow and is not injected by default.
Accepted task-specific clarifications may update a work order through an explicit revision;
canonical harness changes still require a reviewed proposal and appropriate evaluation.

This records an agreed design principle. A separate interpretation store and automatic improvement
workflow have not been implemented.

## Agreed direction: versioned baselines and explicit rollback

The user wants snapshots of system configuration and deliberate rollback support. A reproducible
baseline should identify the harness revision, prompt/task-template version, work-order revision,
runtime adapter/version, selected model and settings, tool permissions, verification definition,
and relevant source/environment identities. External provider behavior may still change; a
configuration snapshot is not a guarantee of identical model output. Reference secrets through
their configured identities without copying credential values into snapshots or logs.

Task-scope guidance may be codified in prompts and templates, with enforcement provided separately
by runtime permissions and harness checks. Repeated comparable escalations can motivate a template
change. Request frequency and approval alone do not prove benefit; evaluate subsequent outcomes
and task-specific tradeoffs before generalizing. No numerical promotion threshold is selected.

Rollback means explicitly selecting an earlier approved baseline for subsequent execution and
recording that selection. Preserve both the experiment and its evidence rather than deleting
unfavorable results or rewriting history. Running tasks should retain their assigned baseline;
mid-task changes require an explicit, recorded transition.

Reverting configuration does not undo repository edits, launched processes, database writes, or
external actions. Those require separate recovery mechanisms appropriate to the affected system.
The current implementation has task versions, events, and source fingerprints but not complete
baseline snapshots, a baseline promotion workflow, or a rollback command. These remain design
requirements for future implementation.

### Active-attempt configuration boundary

The user explicitly chose to keep a running worker on its original configuration, avoiding changed
goals or operating rules during implementation. Publishing or promoting another baseline should
affect subsequent attempts, not silently update an active attempt. A task retry may adopt a new
baseline only through a recorded assignment, preserving the previous attempt and its evidence.

Pinning requires an immutable configuration snapshot or equivalent versioned inputs; recording a
label while reading mutable prompt/config files is insufficient. Relevant retrieved norms and
acceptance definitions also need version identities. The baseline stays fixed while the worker's
working context, observations, and implementation can continue evolving normally.

An urgent intervention may explicitly stop an attempt and authorize a replacement. It should be
recorded as an interruption and new assignment, not represented as uninterrupted execution under
the original conditions. Complete configuration pinning is still proposed, not implemented.

### Selective evidence and tool-catalog context

The user chose compact reports with references that the orchestrator can inspect selectively.
They also asked that tool-option bloat be recorded as a possible downside, even if they expect
frontier-model capacity to make it less problematic in practice. That expectation remains an
evaluation hypothesis, not an established performance result for this harness.

Artifact references and tool definitions are separate costs. Many artifact references can be served
through a small retrieval interface rather than one tool per artifact. Selected content enters
context only on retrieval; tool descriptions and schemas may consume standing input context when
exposed. A larger supported window does not itself establish low cost or reliable tool selection.

Measure exposed tool-schema tokens where observable, report bytes/tokens, retrieved-evidence
tokens, redundant reads, tool-selection failures, total frontier cost, and acceptance quality.
Prefer a small coherent retrieval surface initially, without an arbitrary tool-count cap or
assuming a large catalog necessarily causes failure. The current CLI does not yet expose a
general bounded artifact-retrieval tool; the manager inspected local evidence through available
filesystem tools in the first trial.

## Recovery discussion: receipts and status probes

A proposed launcher wrapper could write attempt-linked start and completion receipts independently
of coordinator database updates. This adds corroborating execution evidence without model calls,
but has implementation, I/O, and failure-recovery cost. It does not prove that coordinator and
worker are continuously synchronized. Receipt production should be ordinary code, not a requested
model-authored status claim. This wrapper is not implemented.

Separate four concerns: attempt ID identifies the execution, timestamps describe observed events,
a recovery trigger determines when to inspect, and an execution identity/runtime status probe
helps determine what is happening. Triggers can include coordinator restart, an explicit inspection,
a runtime disconnect, or a configured periodic check. A timer is optional and no threshold has been
selected. Elapsed time can request investigation but cannot prove a worker stopped.

Artifact existence and log activity are supporting evidence, not authoritative liveness checks.
A quiet worker may still be active; stale files can remain after death. A matching completion
receipt provides a recorded launcher outcome but does not prove all descendants stopped. A failed
probe, missing receipt, or stale heartbeat leaves uncertainty. PID alone is insufficient because
it can be reused; execution identity needs an attempt association plus stronger process/runtime
identity where available.

Recovery should distinguish matching execution observed active, recorded completion, confirmed
stopped, and unknown. Active execution should be monitored or reattached only if supported.
Completion should lead to report validation and independent verification. Relaunch should require
confirmation that the previous attempt cannot continue producing side effects; otherwise preserve
unknown state for explicit reconciliation. Repeated notification delivery can use a stable event ID
for deduplication, but launching another worker is a separate operation with separate safeguards.

### Recovery exercise: hashes and overlapping writers

The user proposed checking file hashes when worker status is uncertain. Hashes detect changed
content and stale evidence; they do not establish liveness, correctness, or exclusive write access.
An unchanged hash may mean a worker is thinking or waiting. A changed hash may come from another
process. A worker can resume immediately after inspection, so an observation interval cannot prove
future writes are impossible.

An attempt ID identifies an execution; it is not a lock. Ledger claim validation prevents duplicate
claims of the same eligible state, but does not stop an existing worker after erroneous recovery.
A replacement's different ID does not deduplicate its side effects against the original worker.

A coding-specific isolation option is a separate worktree per attempt, with only explicitly selected
results promoted through review against the current integration base. This prevents competing edits
to the same checkout but does not isolate external services or all shared Git operations. The
current implementation uses the supplied target directory; it does not provision or enforce this
isolation. The option remains under discussion.

Locks require cooperating writers. A lease expiring does not stop a paused worker from resuming.
Fencing rejects stale writers only when the actual write boundary enforces an ownership generation;
ordinary arbitrary shell/file tools do not automatically enforce one.

## Agreed baseline: worktree per attempt

The user explicitly chose a separate worktree per worker attempt as an important baseline. A
replacement must not inherit concurrent write access to the previous attempt's checkout. Record
attempt/worktree association and integrate only an explicitly reviewed result. This baseline is
not yet enforced by the current dispatch implementation. Worktrees share underlying Git metadata
and do not provide process, credential, container, or external-service isolation by themselves.

### Shared test infrastructure: scheduling, identity, and isolation

The user identified shared LocalStack state as another concurrency boundary: workers may need
different fixtures, infrastructure, and data, and one worker's setup or cleanup can invalidate
another's run. Mixed logs also increase diagnostic ambiguity and model context. They proposed a
queue to coordinate execution and prevent duplicate runs. Exact queue/storage technology and
resource-allocation implementation remain open.

Distinguish audit records (who did what), idempotent request handling (the same submitted request
should not create duplicate runs), scheduling (which run may start), and isolation (which resources
an active run may mutate). A queue alone does not establish exactly-once execution or external-side
effect deduplication. Each intentional verification execution needs its own run identity; delivery
retries reuse their existing request identity rather than accidentally allocating another run.

For one shared LocalStack environment, the proposed conservative baseline is one owner for the full
setup, seed, execute, collect, and cleanup lifecycle. Pending runs remain queued. A durable
environment reservation should associate the owner attempt/run with a readiness/cleanup state.
Only release it after shutdown or cleanup is confirmed. If a parent disappears while a worker may
still access the environment, mark it unavailable pending reconciliation rather than granting it
to the next queued run. Queue implementations and ownership checks must cover all mutation paths;
arbitrary worker shell access would not enforce this boundary automatically.

Future parallelism can use independent environments or resource namespaces, but namespacing alone
does not protect shared account settings or destructive global reset commands. Record environment
identity and fixture definition with each run; scope artifact/log collection to that run and expose
bounded diagnostic results to models. Do not routinely stream the entire shared service log into
every worker's context.

These are requirements and proposed mechanisms, not an implemented LocalStack scheduler. The
current verifier does not provide Docker/LocalStack lifecycle profiles, resource reservations, or
isolation guarantees. Existing worktree and process recovery limitations remain explicit.

### General test environments and failure attribution

The user clarified that shared verification infrastructure is not specific to LocalStack. An
environment can contain PostgreSQL, Redis, queues, object storage, or multiple services. Ownership
and readiness should cover the required resource set, including fixture setup, asynchronous work,
evidence collection, and cleanup. Not all resources must be containers; isolation can use separate
instances or narrower namespaces where the fixture contract supports them. A database schema does
not isolate server-wide configuration or destructive administrative operations.

The user emphasized accurate tracing and logs as the basis for failure investigation. Associate
events and artifacts with task, attempt, verification run, source snapshot, environment identity,
fixture version, and operation/phase. Propagate run correlation into application/background-job
events where feasible. Record setup, test assertions, environment health, and cleanup outcomes
separately. Mark absent instrumentation explicitly rather than claiming complete attribution.

Observability locates failures and supplies evidence for causal hypotheses. It does not guarantee
that every cause is recorded or that a failed assertion proves an implementation defect. A missing
database row could reflect failed application logic, unfinished asynchronous work, or another
run's cleanup. Preserve unknown or mixed attribution where evidence is insufficient. A clean
isolated reproduction can strengthen a diagnosis; it does not retroactively make the original
uncertain run conclusive.

Use isolation/ownership to prevent interference and traces to inspect behavior. Full logs belong
in run artifacts, with bounded summaries and selected excerpts delivered to models. Do not infer
that all tests must use exclusive shared infrastructure if independent environments are available.
The general environment lifecycle, correlation propagation, and adapters remain future work.

### Readiness and verification outcomes

The user proposed preflight checks for dependency readiness before acceptance tests execute.
If PostgreSQL never becomes ready, record a setup/infrastructure failure and mark acceptance
criteria unverified, rather than reporting an application assertion failure. Container existence
alone is insufficient readiness; a profile should check the operations required by its tests,
such as connectivity and expected schema/fixtures.

Passing preflight establishes readiness at that time, not throughout the run. Retain dependency
health and lifecycle observations during execution and distinguish assertion failures under a
healthy environment from infrastructure disruption or inconclusive/mixed results. Preserve
environment ownership through evidence collection and controlled cleanup; a failing assertion does
not itself authorize another run to reset the environment. Keeping a failed environment for
inspection should be an explicit retention action, not indefinite default ownership.

Deduplicate repeated delivery of the same run result by its run/event identity. Similar failures
across intentional executions may share a diagnostic fingerprint for grouping, but retain each
run and its outcome. Repeated failure signatures alone do not prove identical root causes.

### Readiness probes, session continuity, and current readiness

Do not assume every dependency call needs a separate health probe. A probe can succeed and the
subsequent request can still fail. Prefer environment preflight plus instrumentation of real
operations and relevant service lifecycle events; add targeted diagnostics on failure. Keep
transport/service errors distinct from failed assertions. HTTP 4xx/5xx responses aid diagnosis but
do not establish root cause; PostgreSQL and other dependencies have their own error protocols.

The recorded live trial used OpenCode with DeepSeek Flash, changed only notes.py, passed two
independent public-CLI tests, and was explicitly accepted. The suite subsequently passed 54 tests
after lifecycle failure-injection coverage. Docker/LocalStack profiles, environment ownership,
per-attempt worktree provisioning, and a receipt wrapper remain proposed rather than operational.

Installed OpenCode help confirms explicit `run --session ID`, `--continue`, and `--fork` options.
Our adapter currently does not supply these flags or persist the runtime session ID as a reusable
binding. Thus follow-up session continuity is a real gap in the baseline, not an inherent CLI
limitation. Avoid implicit last-session selection in a concurrent harness.

A proposed continuation should bind task, attempt, runtime session, workspace, and configuration
version. Append an explicit follow-up for related work while preserving that binding; a fresh
isolated attempt or changed authority may need a new session or a supported fork. Do not silently
resume an old session into a replacement worktree with incompatible assumptions.

Provider prompt caching is separate from local process/server startup and persisted conversation
history. A new CLI invocation does not alone prove a cache miss; resuming a session does not
guarantee a hit. OpenCode's [CLI documentation](https://opencode.ai/docs/cli/commands/) describes
session continuation, and its [Console harness guidance](https://opencode.ai/docs/console/harnesses/)
calls for stable session identity for routing/cache reuse. Actual usage must be measured for the
selected provider/model, timing, and request prefix. No cache-hit or cost claim is established by
the existing single-turn trial.

### Theoretical review: acceptance ownership and escalation feedback

The user and manager own intended outcomes and acceptance criteria. The worker owns implementation
reasoning within its assignment and may challenge contradictory, impossible, or insufficient
criteria with evidence. Deterministic execution supports reliable observations; meaningful test
selection supports validity. Passing mocked-component tests may establish those local behaviors
without establishing the requested end-to-end workflow.

When an acceptance criterion requires work beyond assigned scope, the worker should send a bounded
escalation: the criterion affected, observed obstacle, attempted in-scope resolution, evidence,
proposed scope change, and smallest decision required. It must not silently expand authority.
Explanations should summarize the obstacle and recommendation, not expose private reasoning traces.

The user identified these escalations as a future harness-improvement feedback loop. Preserve the
original work order and configuration version, worker request, independent observations, manager/user
resolution, subsequent outcome, and any additional cost. Potential diagnoses include ambiguous
requirements, overly narrow scope, missing tools, environment failures, weak acceptance coverage,
or implementation errors. These are reviewable hypotheses, not automatically proven categories.

Frequent escalations alone do not establish that constraints should be loosened: the requests may
also reflect premature delegation of implementation reasoning. Conversely, silence is not proof
of adequate scope; the worker may remain blocked or proceed incorrectly. Evaluate the eventual
outcome and replay representative cases before promoting a scope, instruction, tool, or policy
change. Keep changes task-specific until evidence supports generalization, with human approval for
canonical policy changes. This feedback loop is a proposed use of recorded evidence, not an
implemented automatic harness optimizer.

### Dispatch atomicity review

Code review identified a lifecycle gap: building `argv` only constructs a list. The current code
commits `running` and `dispatch_started` before writing prompt artifacts and calling
`subprocess.run()`. A crash or artifact-write failure in that interval leaves a recorded running
attempt that never launched. A parent crash after launch can instead leave a real worker whose
result has not been recorded. The baseline does not reconcile these cases.

`_record()` makes the task update and event insertion atomic within SQLite and uses a version
check to reject competing claims. SQLite cannot atomically commit an operating-system process
launch. Moving launch inside the database transaction or merely reversing the operations does not
remove the failure window.

Proposed next refinement: prepare artifacts, atomically claim the task as `starting`, launch with
`Popen`, then record process identity and observed `running` state. This means process creation was
observed, not that the model is ready. Worker readiness would need an explicit acknowledgment.
The launch-to-record gap still requires recovery: record durable attempt identities, distinguish
unknown/interrupted state, and reconcile before relaunching. PID alone is insufficient because PIDs
can be reused. Do not promise exactly-once execution or retry an ambiguous launch automatically.

Add failure-injection coverage for artifact-write failure, competing dispatch, launch failure,
parent failure before launch, and parent failure after launch before recording its identity.
This is a proposed correction; no lifecycle implementation has been changed during this review.

### Reading the implemented dispatch path

The current implementation is synchronous. `dispatch()` launches an OpenCode child process through
`subprocess.Popen()`, records observed running state, and waits using `communicate()`. It does not
periodically poll worker status and does
not implement a completion callback. Terminal tooling may poll the long-running harness command;
that is a separate layer from coordination itself.

The worker sends its substantive result by writing the requested `worker-report.json`. The harness
reads that file after the worker process exits, validates it, records independent file-change
observations, and returns task state. The CLI renders a bounded JSON view of that state. `show` can
inspect persisted state from another invocation, but no automatic poll loop exists.

The dispatch stages are load/guard task, allocate attempt and artifact paths, construct prompt,
construct runtime argv, prepare artifacts, atomically claim starting state, launch and record
running state, wait with stdout/stderr redirected to artifacts,
validate the worker report, inspect file changes against scope, persist the outcome, and return.
Dispatch completion means reported or worker-failed; verification and review are separate calls.

In the signature, `self` is the coordinator instance, `task_id` identifies the stored assignment,
and `*` makes optional arguments keyword-only. `command=None` selects OpenCode; an explicit argv
sequence selects a controlled process worker, primarily for testing. `model` selects the OpenCode
model when that adapter is used. The function returns task state, while the CLI applies `view()`.

An eventual asynchronous adapter could publish task-completed notifications after durable state
is recorded, with task/attempt IDs and a report reference. Delivery acknowledgment, duplicate
handling, restart recovery, and runtime support would need tests. A notification need not contain
the transcript or automatically trigger a frontier-model invocation. Polling may remain a fallback.
This is a future option, not implemented behavior.

- First implementation checkpoint: `docs/specs/coordination-v1.md` describes the executable local
  slice and limitations. A disposable OpenCode/DeepSeek run changed only the assigned note-search
  file, passed two independent E2E acceptance tests, and received explicit review. Its raw worker
  output was 97,160 bytes and its structured report was 784 bytes. These are artifact byte sizes,
  not token/cost measurements or evidence of general performance improvement.

- 2026-11-16: Initial topology proposal recorded. Awaiting questions and a user decision.
- 2026-11-17: Added an API/client walkthrough, bounded clarification requests, artifact release
  authority, coordinator limitations, runtime context/cache constraints, and an incremental scope.
  The communication topology remains unaccepted.
