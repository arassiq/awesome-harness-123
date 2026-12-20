# Delegation evaluation: coordination, norms, and execution

Status: Discussion draft, 2026-12-08. No model calls or policy promotions authorized by this document.

## Question

Does bounded coordination reduce manager cost/context per accepted task without reducing quality?
Separately: can the worker find applicable norms, and can it execute when given the right guidance?
Cheap token pricing, available guidance, delivered guidance, and reliable execution are different claims.

## Verified starting point

- The GLM-5.3-Flash candidate was not accepted or integrated. Four expanded acceptance cases fail
  on the current checkout; initialization and existing parser/lifecycle checks in the focused run pass.
- Root and installable AGENTS instructions point to the norm index. The coordinator does not
  deterministically resolve and inject a bundle into each assignment.
- `harness norms resolve . --language python --task implementation --json` currently fails because
  this checkout has no desired-state `harness.toml`. Record this as setup failure, not empty retrieval.
- Python norm files remain drafts; do not enable them to manufacture a gold corpus. Curate reviewed
  task-specific fixture norms for evaluation, separate from canonical policy.

## Initial comparative arms

A. Direct OpenCode worker with an ordinary concise handoff.
B. Same worker through the coordinator with its bounded structured report/evidence interfaces.

Both receive identical task, initial source, manager-approved compact norm bundle, tool capabilities,
permissions, and manager verification obligations. Pin model/provider/runtime/effort, or mark unsupported
settings unknown. These compare coordination/reporting, not model quality or retrieval. Do not give
the direct baseline a deliberately verbose transcript. Fix assignment/artifact-path defects first.

## Diagnostic arms

C. Coordinator with discovery instead of supplied norms: same task and corpus, index/resolver available,
worker selects guidance. Compare B/C for the effect of discovery versus supplied task-relevant norms.
Do not give C extra norms/tools or change permission boundaries.

D. Oracle-assisted coordinator: supply the reviewed applicable norms and known sufficient tool call(s)
and arguments, but require the worker to execute them and complete the task. Supply no implementation
patch or expected test output. This is assisted execution, not normal end-to-end performance or a
guaranteed upper bound. It changes both discovery and tool-selection help relative to C, so a gap
cannot identify one root cause without further controlled comparisons. Permit equivalent correct
tool strategies in normal arms; exact sequence matching is not task correctness.

Start with A/B. Use C/D on a small diagnostic subset; do not multiply every task/model/effort arm
before successful execution and trustworthy accounting exist. Native Codex delegation is a later
system comparison, not a coordinator-only ablation.

## Gold task record and instrumentation

Record objective, immutable source identity, approved norm IDs/content hashes and applicability
rationale, forbidden actions, independent acceptance checks, and sufficient tool references.
Keep hidden assertion details and reference solutions out of worker prompts. A gold norm set can
include acceptable alternatives and explicitly irrelevant distractors; it need not imply one code patch.

Track separately: eligible norms; selected norms; delivered content/hash and delivery mechanism;
successful runtime reads/tool results; and observed compliance in the final code/behavior. Tool reads
and citations are exposure evidence, not proof of attention or understanding. Record missed required
norms and irrelevant material retrieved. Failures/empty selection/truncated output must be distinct.
Fixture checks should exercise norm-sensitive behavior, not merely ask the worker to claim it read a file.

## Outcomes and controls

- Primary: independently accepted tasks and total manager-plus-worker cost per accepted task.
- Also: norm compliance, unauthorized changes, false-success reports, escalations, retries, wall time,
  manager input/output and worker input/output/cache categories, evidence bytes read, and allowance use.
- Track failed attempts, setup failures, and correction costs; separate reusable setup investment from
  recurring execution cost without hiding either. Unknown billed cost stays unknown.
- Use paired tasks/source snapshots, frozen independent checks, fresh sessions, and balanced run order.
  Record actual provider cache usage; a fresh session does not prove a cold cache. Never mix unreported
  warm/cold conditions. Repeat before reliability claims; a tiny pilot reports cases, not a stable rate.
- Define manager intervention/stop rules before execution; no invented retry budgets. Preserve every
  assignment and outcome, including rejected work. Exclude private notes/keys from fixtures and traces.

## External evidence checked 2026-12-08

[Go catalog](https://opencode.ai/console/go) lists GLM-5.3-Flash with exclusive-use monthly usage
limits of $60 (Go) / $180 (Go Plus); these are not the subscription price or per-task spend.
[Go documentation](https://opencode.ai/docs/console/go/) explains shared allowance and per-response
`opencode.allowance`; request-count estimates are not task throughput. We have not yet captured
that field in the trial's usage summary or established billed marginal task cost.
[Developer model card](https://huggingface.co/zai-org/GLM-5.3-Flash) reports coding evaluations under
other harness protocols; they do not establish reliability in this OpenCode setup.

Open decision: run only A/B first, or include a small oracle diagnostic subset in the same pilot?

## Cross-repository usability prerequisite

Clarification from the user: the setup concern is installing/using the harness in other repos and
worktrees, not only permissions in the earlier comparative eval runner.

Existing `harness init TARGET --apply` installs the portable baseline and OpenCode projection.
Default local installation excludes its files from Git, so another checkout/worktree must not be
assumed initialized. Existing target AGENTS files are preserved, which also means initialization
does not automatically add the norms pointer to a custom AGENTS file. Shared policy is vendored
into each target; source-library edits are not automatically propagated to existing installations.

Proposed next portability acceptance path, before a performance comparison:

1. Install a pinned harness build and verify the actual CLI/module version being invoked.
2. Initialize a disposable target repo; prove status/drift checks, scoped norm resolution and a
   real OpenCode tool invocation use that target's configuration. Do not rely only on plugin-file presence.
3. Preserve an existing custom AGENTS file; surface the missing discovery pointer and propose a
   reviewed addition rather than silently overwriting instructions. No draft-policy activation.
4. Create a second Git worktree and explicitly bootstrap it. Verify the same runtime prerequisites,
   target-local state, plugin availability and approved norm selection there. Later connect this
   idempotent bootstrap to workspace setup; no hidden config/credential copying.
5. Run a small end-to-end worker task in the target through verification/review, without exposing
   private materials, broadening permissions or enabling unsupported active Cliff integration.

The existing init E2E tests cover generated files and norm selection/preservation, not this entire
real-runtime cross-repository/worktree path. This is the next usability gate, not a completed feature.

## Domain cases and norm-driven assignments

User-requested direction: begin with five gold cases per selected subject area, including
OpenTofu/infrastructure work relevant to a real project. Implement the setup/assignment conditions
before constructing the scored gold dataset. Exact role profiles and representation below remain
discussion proposals, not promoted canonical norms or permission changes.

Five cases are an exploratory domain pilot, not evidence of production-wide accuracy. Publish the
case selection rationale and individual outcomes, not only a pass rate. Distinguish locally authored
public cases from an established external public benchmark. Do not choose only tasks the model
already passed or redesign frozen cases after observing failures. Use separate development fixtures
for implementation/debugging; freeze scored inputs, acceptance checks and applicable policy versions
before scored calls. Revisions start a new dataset version and retain earlier failures.

### Responsibilities

- Orchestrator guidance: how to scope assignments, resolve/apply policy, choose independent
  verification, review bounded evidence, and handle uncertainty or scope requests. These rules do
  not contain task solutions. The human approves canonical guidance before activation.
- Domain guidance: project-approved subject-specific constraints and references, selected for the
  task. Distinguish OpenTofu tool/version/provider behavior from any Terraform compatibility claim;
  validate fixtures against the actual pinned toolchain. Infrastructure evals should use controlled
  local fixtures, not real cloud deployments/credentials by default.
- Worker assignment: the user's objective, immutable source identity, allowed mutation scope,
  selected applicable guidance, runtime/model/tool configuration, and worker-safe check commands.
  Norms constrain an objective; they do not invent it or grant tool/OS authority.

### Assignment preparation contract

1. Validate target setup, configured norm source, schema and pinned runtime/tool prerequisites.
   Missing configuration or required guidance must fail before a paid model call. A valid empty
   selection is recorded distinctly from resolver failure; do not fabricate or activate drafts.
2. Resolve approved orchestrator guidance and relevant domain/worker guidance. Keep unrelated
   policies out of the assignment. Preserve stable ordering and separate reusable role instructions
   from task-specific content so task updates do not unnecessarily rewrite stable prefixes.
3. Assemble prompts/CLI arguments from explicit validated fields and resolved guidance. Record the
   exact assignment, bundle IDs/content hashes and tool settings delivered to the runtime. Distinguish
   model-proposed scope/verification from manager-approved values and deterministic assembly.
4. Provide exact runnable worker checks with allowed output destinations; verifier-only placeholders
   are not worker commands. Keep independent assertions/reference solutions outside worker context.
5. Preflight actual tool/plugin availability and norm retrieval in a disposable target and new
   worktree. File presence alone is insufficient. Do not run scored cases until this path works.

The evals must distinguish orchestrator selection errors, delivery failures, worker retrieval errors,
execution errors, policy violations, verification failures and infrastructure failures. Record what
was selected/delivered and runtime retrieval evidence without claiming proof of cognitive ingestion.

### What init does today versus the proposed experience

Today init supplies generic project instructions, configuration, norm files and optional generated
OpenCode integration. It does not launch/configure a separate orchestrator model, install a dedicated
orchestrator role profile, or automatically run assignment preparation for each delegation. The
current Codex conversation/human supplies that manager behavior explicitly.

Proposed experience: init installs the approved portable role guidance and thin runtime-specific
bindings alongside the baseline. Manager and worker use the same assignment-preparation contract;
credentials/model authentication stay runtime-owned, and initiating an agent remains an explicit
action. Adding a role to the baseline is not permission to overwrite custom target AGENTS files.

Near-term order: cross-repo bootstrap proof; reviewed minimal role/domain guidance and assignment
preparation; unscored end-to-end fixture; then five frozen cases per chosen subject and comparative
arms. Do not make a new frontend, learned router or broad norms corpus prerequisites.
