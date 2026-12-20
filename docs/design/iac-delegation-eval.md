# OpenTofu delegation pilot

Status: implementation pilot, 2026-12-20. No canonical policy promotion.

The user selected a longer, realistic workflow as the first comparative case.
See [production OpenTofu shared prompt](iac-production-eval-prompt.md) for the draft
common architecture and arm-specific execution instructions. The S3 fixture remains
an evaluator-development control. Frontier target: GPT-6.2 Sol, medium effort;
worker target: DeepSeek 4.1. Exact runtime bindings remain a preflight requirement.

## Question

Can the same frontier model plan and review an implementation completed with cheaper workers,
without reducing acceptance quality, and with less total cost or elapsed time?

First case: secure S3 storage with a scoped IAM policy. The public contract is a bucket name and
ARN plus a policy document for a future upload API. The storage and policy files can be authored
independently after the planner agrees on resource names. This is a constrained development case,
not a production AWS deployment or an external benchmark.

## Arms

- A: frontier plans, implements both files, integrates and reviews.
- B: same frontier plans, delegates bounded assignments sequentially, integrates and reviews.
- C: same frontier plans, delegates independent assignments concurrently, integrates and reviews.

Keep the starting fixture, task, acceptance test, model version/effort per role, and allowed
capabilities fixed. For the first diagnostic the harness worker uses native on-demand norms;
no automatic rule-body injection. Preserve each plan and assignment, worker artifact, resulting
patch and independent verifier result. Review is not equivalent to verification.

Parallel dispatch requires independent write sets and agreed interface names. A later task
depending on an actual prior implementation must use its verified output, not a stale initial
snapshot. Disjoint patches are integrated from individual attempt worktrees, never merged
automatically into the user branch. Overlap or unexpected files fail integration.

## Scope and scoring

The fixture uses native OpenTofu JSON configuration for its candidate resource files, enabling
an intentionally narrow allowlist at the independent verifier boundary. Fixed provider/root
configuration and assertions are manager-owned. No arbitrary sources, backend changes, data
sources, file-reading expressions, provisioners, scripts or AWS credentials in the verifier
input. OpenTofu's mock provider exercises its actual schema and dependency graph offline after
the pinned provider is installed. A mocked result is not deployed IAM or S3 behavior.

Total wall time starts before frontier planning, ends after independent verification and manager
review; include failed work, setup and integration separately. Record per-role token categories,
provider/runtime/model and missing telemetry; billed dollars unknown unless supported by evidence.
Sequential and parallel arms report per-worker durations and overall actual wall time, not the
sum of overlapping intervals. One result per arm is a pilot only.

Next: an API consumes the same bucket name and prefix-scoped policy contract, with independent
HTTP/LocalStack assertions for upload/read behavior and forbidden cross-prefix access. Do not
require API implementation for the initial IaC case.

## Constraint ablation (discussion draft)

Use DeepSeek 4.1 as the worker family requested by the user; record the exact provider/model ID
and effort, and hold these constant across worker arms. First inspect the installed catalog.
No score exists yet. Use safety boundaries in every arm; never grant live AWS credentials,
allow deployment, or relax filesystem isolation to make a baseline look less constrained.

Distinguish permissions, tools, instructions and decomposition. More tools can increase
context cost while useful tools can improve performance. Removing a write boundary and
removing a tool description are not the same intervention.

| Arm | Model | Runtime / intervention | Isolates |
| --- | --- | --- | --- |
| T0 | None | Scripted search/read, edit, validation and coordinator handoff | Tool/adapter correctness, independent of model |
| O0 | None | Known-good implementation; bad mutations | Verifier validity, not model capability |
| M0 | DeepSeek | Direct OpenCode, basic read/edit/search/test, concise complete task | Worker baseline within same safety boundary |
| M1 | DeepSeek | M0 + optional norm tools, no extra instructions | Tool availability |
| M2 | DeepSeek | M1 + short lookup cue | Instruction effect |
| O1 | DeepSeek | M1 + exact applicable guidance supplied | Retrieval vs execution diagnostic |
| H0 | DeepSeek | M1 through coordinator, same task and writable files, bounded handoff | Coordinator overhead as a bundle |
| H1 | DeepSeek | H0 + per-file assignments, explicit interface/scope | Decomposition and scope effect |
| F | Frontier | Same task; direct planning/implementation/review | Full-system baseline |
| S | Frontier + DeepSeek | Frontier plans, scoped worker assignment(s), serial, review | Full-system comparison |
| P | Frontier + DeepSeek | Same frozen plan and assignments as S, concurrent | Parallel scheduling effect |

The M arms deliberately keep the same runtime, data access, norm corpus and safety rules.
Do not claim an unconstrained model baseline: tool-free text generation cannot edit the repo
and is not a matched task. For M0, basic tools must still allow access to local source;
keep plain file access to notes constant or run a separate information-access ablation.
H0 adds several coordinator affordances together; split individual components only when
its measured delta motivates it. H1 additionally changes allocation of work; record both
task and worker-level outcomes. The frontier system arms may pick their own design plan
and task split; for S/P isolate scheduling by replaying one frozen frontier plan.

Start T0/O0 offline, then M0/M1/H0, then F/S/P. M2/O1/H1 are diagnostic extensions on
misses, not automatic expensive retries or a substitute for a frozen score. Keep failures
and contract/versioned artifacts. Run multiple independent cases and counterbalance order.

Research:

- [HarnessTax, December 2026](https://arxiv.org/abs/2612.05657): eight models across three
  harnesses; substantial cost differences with generally little detectable success difference;
  Codex subagent enablement increased cost 3x on one benchmark without a measured gain.
  This motivates measuring tool schema/prefix overhead and delegated work, not assuming benefit.
- [How Much of a Harness Does a Strong Agent Need?, September 2026](https://arxiv.org/abs/2609.40303):
  minimal single-agent runtime matched elaborate systems under equal time in ML engineering.
  Different task family; supports a strong simple baseline, not predicting DeepSeek IaC results.
- [Same Model, Different Harness, August 2026](https://arxiv.org/abs/2608.26218):
  reduced older tool outputs plus stalled-work handling improved tight-context coding outcomes.
  A useful constraint may protect model capability; do not remove all mechanisms indiscriminately.
- [Evaluating AGENTS.md, v3](https://arxiv.org/abs/2602.11988v3): more instructions can induce
  extra activity without improved issue resolution. Compare a concise cue separately from tooling.

The papers don't establish that narrower scope necessarily harms DeepSeek 4.1. Log missing
capability, inability to find guidance, incorrect implementation, out-of-scope edits,
unnecessary escalation, incomplete reporting and verifier errors distinctly. Compare accepted
task cost including all frontier and worker calls, not cost of the successful final run alone.

## Development fixture evidence (2026-12-20)

Three offline Python tests passed (identical inputs, broad IAM action rejected, unsafe expression
rejected). Known-good S3 control passed pinned provider init, validation and mocked apply/assertions
after correcting an assertion for the provider's set-valued encryption rule. The negative control
with `block_public_policy=false` passed schema validation but failed the intended public-access
assertion. Logs in `.harness/runs/iac-s3-dev-20261220/` include the initial restricted-network
setup failure, the assertion defect, the corrected positive control and the negative control.
These are verifier development results, not model scores. No hosted model or AWS deployment ran.

## Scope flexibility and manager-token cost (discussion proposal)

Current code: `validate_order` requires a nonempty scope; `Coordinator._execute_worker`
includes the order in the prompt and compares changed-file hashes after exit. An out-of-scope
change causes `worker_failed`. This is not a filesystem write sandbox. Git isolates the
attempt's checkout, and the coordinator observes its final diff; it cannot prevent all
external or intermediate effects. A broad scope does not grant new OS permissions.

Hypothesis: the frontier manager should specify objectives, contracts, non-negotiable invariants
and independent acceptance, while DeepSeek selects implementation files. Planning an exact
file list prematurely can spend expensive manager tokens and create unnecessary escalations.
Conversely a broad assignment can increase worker exploration, unrelated diffs and integration
review. Neither direction is established by the present trials.

First compare on the same whole task, without changing model, tools or decomposition:

| Scope arm | Assignment | Acceptance boundary |
| --- | --- | --- |
| Strict file scope | Named expected implementation files | Existing out-of-scope failure |
| Component scope | Cohesive directory or complete disposable task repo | Same existing scope mechanism with broader approved glob |
| Review-first scope (proposed) | Objective and protected paths, no predeclared ordinary file list | Observe all changes; unexpected paths need independent review before integration |

Review-first is not implemented. Keep protected acceptance tests, evaluator source, credentials,
production infrastructure and unrelated checkouts outside the writable boundary in all arms.
Do not remove scope checking globally or accept any patch simply because tests passed.
Parallel workers still need independently integrable ownership or explicit conflict inspection;
record collisions and retry costs. Test broader scope with one worker first, then parallelize
at component boundaries, rather than give all parallel workers the same unrestricted write set.

Measure the frontier's planning, handoff, review, and correction usage separately from worker
usage. Compare actual elapsed time through acceptance, aggregate model spend per accepted task
including failures and retries, and total changed/inspected files. Measure quota/provider-reported
usage and estimated dollars separately, and mark unavailable cost data unknown. Lower manager
context alone is not a cost win if worker retries or review absorb the savings. Use a common
semantic verifier for all arms; the restricted JSON development fixture is not sufficient to
measure freedom to introduce necessary files or choose HCL implementation structure.
