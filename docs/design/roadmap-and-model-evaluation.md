# Current milestone, delegation readiness, and worker-model evaluation

Status: Working plan for discussion, 2026-12-03. No subagents launched, paid benchmark scheduled,
model routing policy changed, or source reorganization authorized by this document.

## Verified current milestone

Commit `fdf170a` is pushed to `main`. The latest completed checks were 82 passed, 2 skipped,
plus lint, type checks, harness validation, and a wheel check for the new portable norm. Only the
untracked editor log remains outside the committed project changes.

Implemented capabilities include safe init/plan/apply and drift handling; portable norm vendoring
and deterministic selection; runtime version inspection; the runtime-neutral Cliff transformation;
and supervised CLI coordination with versioned task state, ordered lifecycle events, per-attempt
worktrees, bounded reports, session follow-ups, independent verification, review, and manual
dispatch reconciliation. Compose-backed verification has prior real PostgreSQL/LocalStack evidence;
the two Docker cases were skipped in the latest ordinary suite, not freshly rerun.

The latest real hosted-worker trial demonstrated an explicit dummy `.env` read denial under
OpenCode `--auto`, followed by allowed work, a valid report, independent integrity verification,
and manager acceptance. Captured tool errors now produce bounded per-turn observations.

Important correction: the Cliff **core** exists, but active Cliff compaction is **not** installed
in the OpenCode adapter. `managed.py` still rejects active configuration pending lifecycle and
history-preservation gates. The earlier adapter research is dated; recheck the pinned/current
upstream API before choosing an implementation. Native compaction collision, immutable canonical
history, tool-call sequence integrity, restart stability, and cache/quality evidence remain gates.

## What remains

Near-term coordination work:

- Settle the shared event envelope and normalize observations through the existing ledger rather
  than add independent log destinations. Current denial ingestion is after process exit, not live.
- Select and test an enforced worker execution environment; linked worktrees and `--auto` are not
  filesystem containment. Keep explicit execution approval until a reviewed boundary is available.
- Extend capability/error handling beyond the one measured tool-error shape; test pending approvals,
  startup failures, interruption/cancellation, retained resources, and verification crash recovery.
- Validate evidence references, clarify unresolved-report review handling, and define private-log
  redaction/retention. Semantic claims cannot be promoted by schema validation alone.
- Establish model inventory, benchmark manifests, usage accounting, and role-specific results before
  automatic model selection. The old three-route pilot was incomplete, not proof of savings.

Other parent-project milestones: finish safe active Cliff integration and its evals; resolve worktree
bootstrap propagation; develop the canonical command/tool catalog and runbook beyond scaffolds;
and, afterward, local knowledge/norm retrieval, content-addressed indexing, broader adapters, and
an API/UI when required. Package grouping is proposed, not performed. Learned decision routing
and autonomous policy evolution are not prerequisites for the next supervised experiments.

## Are we ready to delegate?

Yes for supervised, medium-scope tasks with fixed inputs, distinct file ownership, assigned tests,
separate workspaces, and review before integration. No for unattended autonomous scheduling or
unrestricted concurrent workers on important projects. The implementation is a supervised runner,
not a complete scheduler with dependency resolution, cancellation, and hardened isolation.

Potential lanes after the manager/user freezes shared contracts:

1. **Model inventory/research:** exact Go model IDs, capabilities, context limits, prices/allowances,
   and primary-source links. No inference calls or privacy changes without approval.
2. **Eval fixtures:** representative disposable CLI/backend tasks and fixed acceptance tests in
   owned fixture paths, without touching runtime/state schemas.
3. **Observability implementation:** minimal event payload extension and tests after the event
   contract is accepted. One owner for storage/coordinator schema changes.

Do not give multiple workers overlapping changes to coordinator state, CLI contracts, and the same
test helpers. Snapshot the same baseline where tasks are independent; integrate dependencies
before dispatching dependent work. The manager owns assignment, verification selection, semantic
review, and integration. Checkpoint before a broad package move; do not mix it into every lane.

## Model versus agent setup

Compare model-plus-runtime configurations, not just names. An agent combines a model, prompt,
norm bundle, permissions, tools, context strategy, and task. Hold those fixed for a model comparison;
vary one deliberately when testing the harness. Role winners may differ: bounded implementation,
refactoring, research, review, or structured extraction need different evidence.

Model size has separate fields for total parameters, active parameters, and context capacity.
Use lab/model-card evidence, otherwise mark unknown. A smaller advertised hosted model does not
establish lower quota usage, local RAM consumption, or lower cost per completed task. Benchmark
effective context and tool competence separately from maximum advertised context.

## Current Go accounting evidence

The [official Go documentation](https://opencode.ai/docs/console/go/#usage-limits) says paid models
share one allowance and explains model-dependent consumption. It also documents request-level
`opencode.allowance`. This means equal estimated token dollars can consume different fractions of
the subscription. Account-wide meter differences can be contaminated by unrelated concurrent work.

The [current Console catalog](https://opencode.ai/console/go) lists candidates including DeepSeek
V4.1 Flash, GLM-5.3-Flash, Qwen3.8 Flash, and Kimi K3. Treat these as a candidate set, not ranked
winners or guaranteed availability for this account. Public pages/cache snapshots differ, so pin
the exact IDs and terms at run time. A direct unauthenticated metadata fetch returned HTTP 403 in
this investigation; no account-specific catalog or credentials were inspected.

Do not use estimated requests per window as a task benchmark. Freeze dated price/allowance
metadata per run, verify privacy/region eligibility, and do not enable Extra Usage automatically.
Prefer provider request-level accounting when available; label absent data unknown rather than
zero. The existing subscription `provider_reported_cost = 0` is not a complete cost measurement.

## Evaluation contract

Each result records fixture/version, source snapshot, harness commit, runtime version, model ID
and variant, role/prompt/norm/tool/profile hashes, context strategy, replicate identity, timestamps,
verification identity, outcome, and source/artifact references. Price metadata is versioned too.

Capture:

- independent acceptance, constraint violations, and manager corrections/escalations;
- input, output, reasoning when reported, cached reads/writes, and usage coverage;
- worker and manager usage separately, with explicitly unknown unobserved child usage;
- total task latency, tool calls, denied operations, provider failures, and rate-limit outcomes;
- nominal token-rate estimate, observed allowance consumption, actual extra billed spend when
  available, and human intervention. These are distinct metrics, not interchangeable dollars.

Cached input is ordinarily a subset of reported input; never add it twice. Cost estimation must
follow the provider's accounting convention, including cache-write/output/reasoning treatment.
Compute aggregate cost or allowance per accepted task from **all** attempts, including failures,
rework, verification and manager intervention. With zero accepted tasks, report no accepted result,
not an invented zero-cost score. Show success rate alongside this metric and preserve missing data.

Start with a small representative pilot: bounded CLI fix, multi-file refactor, service-backed
integration change, and denial/recovery behavior. Follow with session continuation/context recovery
and retrieval/review tasks. Keep tests manager-owned and fixed before workers run. Public benchmark
scores are useful screening evidence but must record lab, harness, revision, and protocol; they
do not replace the local tasks. Use only licensed/appropriate benchmark material.

Begin with a few candidate configurations, then expand if the pilot discriminates among them.
Choose task count, replicates, concurrency, and spending cap with the user; arbitrary retry limits
are not experimentally justified. Randomize/interleave model order, distinguish initial/follow-up
cache conditions using reported metrics, and include a separate holdout before promoting routing.
Do not compare one model's fresh cold session with another's warm continuation without disclosure.

First run sequentially to establish correct accounting. Later test explicit concurrency for quota
contention and throughput in separate workspaces/service environments. Select a quality/cost/latency
frontier by role, not a single opaque weighted score, and retain frontier-model escalation where
evidence warrants it. Nothing here implies immediate model training or an autonomous router.

## Next decision

Prioritize the common event/measurement contract and a modest local model-eval pilot, while a
separate narrow spike investigates execution containment and refreshes the Cliff adapter blockers.
Confirm parallel task ownership and an inference budget before launching workers or benchmarks.
