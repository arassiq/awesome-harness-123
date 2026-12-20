# Portable norm baseline: authoring and retrieval

Status: Discussion draft, 2026-12-08. User requested sources before norm authoring; no canonical
norm activation, toolchain replacement or external skill installation performed.

## Objective

Human-readable engineering guidance that improves worker behavior without making every agent read
a large style guide. Initial domains: Python async/API/database/migrations, TypeScript, infrastructure
with Terraform/OpenTofu, and application caching. Keep orchestrator procedure distinct from these
implementation norms. Sources: `../research/agent-norm-source-shortlist.md`.

## Proposed composition

- Keep a tiny always-delivered safety/authority layer, not all Python/TS conventions.
- Select ordinary applicable rules deterministically from target/task metadata before dispatch.
- Retrieve detailed examples, specialized dialect/backend guidance and recipes on demand.
- Chunk by an independently applicable decision, not fixed character windows or every sentence.
  Keep prerequisites together when separating them would make the guidance unsafe or misleading.
- One concise rule, its applicability/exception, rationale and verification approach per decision.
  Fit existing norm metadata and validated headings; do not silently expand the schema for examples.
- Put extended examples in separate on-demand norms. Use `requires` sparingly for real prerequisites;
  avoid graph expansion that loads the entire stack. `related_to` is navigation, not automatic injection.

## Lightweight index

Generate navigation from canonical metadata, not a separately maintained summary corpus. Global
discovery should list domain IDs and one-line scope descriptions; obtain a filtered domain catalog
before listing individual norms if the corpus grows. Each entry needs only stable ID, trigger/summary
and retrieval reference. Keep body text, examples, rationale, duplicate directory trees and long
dependency descriptions out of index results. Scoped injection should not require model traversal.

The current resolver supports deterministic selection; a hierarchical bounded catalog interface is
a proposal, not an existing capability. Measure catalog/bundle size and truncation explicitly rather
than assume one short line per norm scales forever. No universal token cutoff is selected here.

## Initial draft topics, not approved rules

Python: sync/async boundaries; owned task lifetimes/cancellation; errors/resource cleanup; explicit
transactions; AsyncSession ownership; ORM loading/query boundaries; reviewed schema/data migrations;
API validation and independent DB integration tests. TypeScript: strict typing/boundary validation,
promise ownership/errors and the actual server/frontend runtime. Caching: key identity/tenant isolation,
freshness requirements/invalidation, bounded storage, stampede handling and failure behavior. Do not
invent TTLs, retry counts or deadlines from stylistic preference. Application caches and provider
prompt/KV caches need separate guidance and evaluations. Infrastructure: pinned tools/providers,
state/sensitive data, reviewed plans and explicit authority for effects.

## Adoption gate

Inspect source scope, version and license; adapt rather than concatenate packs. Preserve the target
project's approved tools/style. Convert vague cleanliness into reviewable properties: unnecessary
abstraction, duplicated logic, hidden side effects, broad exception handling, misleading types and
unverified claims. Not all are machine-checkable, so retain semantic review instead of pretending
a lint pass proves readable/maintainable code.

Review a small draft slice, test selection/negative selection and required dependencies, execute
examples against pinned dependencies, and capture what the worker received. Compare outcomes on
frozen task cases before promoting rules. A citation/read call alone does not prove compliance.
Do not author reference solutions disguised as norms or expose hidden eval assertions.

## Research-informed recommendation for discussion

See `../research/norm-delivery-context-recall.md` for versioned primary studies and limitations.
The proposed hybrid remains the best starting hypothesis for this harness, not a proven universal
optimum. Separate delivery, discovery and compliance tests; do not equate a norm read/citation with
following it. Keep direct-versus-coordinator comparisons separate from norm-delivery ablations.

Research cautions against generated repository encyclopedias, exhaustive bundles, treating noisy
single-task gains as routing rules, and recursive whole-playbook rewriting. Itemized reviewed
updates are worth testing; autonomous policy changes remain prohibited. Context Hub is the next
reference-layer candidate to inspect, with Context7 as optional external documentation fallback;
neither is selected/installed or guaranteed to cover the full target stack. Graph retrieval is not
a prerequisite absent a measured selector/recall problem. Do not implement a guessed token budget.

## Proposed pilot: what a worker actually reads

Keep the existing Markdown + TOML format. A node is a stable norm ID, not a directory. The
resolver already selects by scope, follows transitive `requires`, deduplicates, sorts, and
rejects active rules that require non-active targets. It renders the selected bodies in full.
Package-aware routing, paged discovery, delivery receipts and aggregate size checks below are
proposed, not existing guarantees. No vector index, graph database or retrieval model in v1.

### Chunk and index contract

One file per independently applicable engineering decision. In **Rule**, name the trigger, action
and exception; in **Rationale**, explain what would go wrong. Optionally include **Examples**, then
**Failure modes**, with a symptom and a check that distinguishes correct from plausible-but-wrong
behavior. Keep the exception with the rule. Put extended recipes behind a separate on-demand ID.
Frontmatter carries scope, status, priority, version, relations and provenance; don't inject it all.
Use upstream docs matched to the project's versions for semantics, curated skills for candidate
examples and reviewed project decisions for local authority.

Starting **experiment settings**, not production limits or literature findings:

| Artifact | What the worker gets | Pilot target (rendered tokens) |
| --- | --- | --- |
| Root index | Seven domain IDs and one-line triggers; fetched only for discovery | Up to 200 total |
| Filtered index | Stable ID + when to open; ID doubles as fetch handle | Up to five rows and 200 total per page |
| Rule | One decision, failure and check | Usually 100–220; editorial review above 300 |
| Optional recipe | One version-matched example, no neighboring sections | Up to 400 per fetch |
| Assignment | Applicable rules and essential prerequisites, in stable order | 800 soft target for incremental norms; measure always-loaded safety separately and in total |

Generate index views from metadata; no hand-maintained second tree, examples or rationales in the
index. These targets allow roughly three substantive rules plus identifiers at dispatch. Measure
with the worker tokenizer if known; label estimates otherwise. Never split a safety condition to
meet a target. Track cumulative reads too: ten small lookups can cost more than one good bundle.

### Graph traversal and delivery

1. Start from the order's task type, touched component and paths. Confirm relevant packages/engine
   from that component's imports, manifest, lockfile or project declaration. Neither a root-wide
   dependency nor a file extension alone establishes applicability. Ask for a missing material
   fact rather than loading every plausible domain.
2. Resolver walks only true prerequisites. Deduplicate shared dependencies; reject prerequisite
   cycles and unresolved conflicts during validation/selection. Treat supersession as a version
   decision, not an invitation to load both. Remove optional material on overflow; if required
   rules still exceed the soft budget, expose their IDs and size for narrowing or explicit approval.
3. Worker gets the rules directly. If a new detail matters, browse a filtered page and fetch one
   named body; related topics and examples are links only. No recursive neighbor expansion.
   Discovery does not grant new write permissions or change the work order.
4. Pin selected IDs, versions and hashes to the attempt. Keep the prefix stable, append additional
   requested material only as needed, and make required rules recoverable after compaction. Log
   selected and delivered IDs separately from independently verified compliance.

### Initial inventory, not a list to inject

| Domain | First decisions to author separately | Example bug |
| --- | --- | --- |
| AWS/cloud | Account/region/effect boundary; least-privilege workload identity; service-specific pagination or redelivery | Listing only the first page loses objects |
| Terraform/OpenTofu | Engine/provider compatibility; module interfaces; state/secret handling; plan vs apply authority | CLI redaction mistaken for protection of stored state |
| Python | Sync/async boundaries, cancellation, resource ownership, error propagation | A blocking call stalls unrelated requests |
| Python packages | boto3 pagination; FastAPI/Pydantic input validation; SQLAlchemy session ownership, transactions and explicit loading; Alembic data-preserving migrations; pytest/HTTPX lifespan and PostgreSQL integration | A column rename becomes drop/add and loses populated data |
| LocalStack | Endpoint/test credentials; service readiness; per-attempt isolation and cleanup; limits of emulator evidence | A test uses a real endpoint or passes against leftover fixtures |
| TypeScript | External input validation, promise ownership, package/runtime boundaries | A type assertion lets malformed JSON reach storage |
| Modular repository | Public module interfaces, dependency direction, test and package ownership | One feature imports another's private storage implementation |

Cross-cutting caching: tenant/key identity, invalidation/freshness, failure behavior only for
cache-related tasks; Redis/framework recipes optional. No guessed TTL. A monorepo is a source
layout; a modular monolith describes application boundaries within a single deployable. Neither
is a universal default; improve the target's existing boundaries before adding new directories.

Additional primary sources: [AWS IAM](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html),
[LocalStack credentials](https://docs.localstack.cloud/aws/capabilities/config/credentials/),
[TypeScript handbook](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html).
See the linked research notes above for the papers, vendor packs and upstream package references.

### Delivery sequence and acceptance gate

Start with a draft vertical slice: list all objects under a prefix through boto3 against LocalStack
in a mixed-stack repo. Scope to pagination, local endpoint and fixture isolation, not every Python
or cloud norm. Force two pages; include an unrelated prefix and prohibit live AWS access. Use the
same repo for a plan-only infrastructure task as a negative routing check. Then expand through
API/database migrations, TypeScript and module boundaries.

Before promotion, initialize a disposable target, dispatch a real worker, inspect its delivered
bundle and verify observable behavior. Compare scoped delivery with full fixture corpus and
index-only discovery; use exact-rule delivery as the diagnostic oracle. Hold safety, task, runtime
and tests constant. Try paraphrases, irrelevant installed packages, absent/conflicting rules,
overflow and post-compaction lookup. Measure required recall, irrelevant IDs, total retrieval
tokens/turns, escaped bugs and cost per accepted task including manager work. Tune on development
fixtures, not on the five held-out pilot cases per domain. Keep the simpler mechanism on a tie.

### Additional first-class domain: building agents and MCP integrations (proposed)

Keep one root entry for agent engineering; do not add a global index row for every pattern. Keep
API pagination and retry ownership under their respective API/reliability topics. Route by what
the worker is *building*, not simply the word “agent” or “pagination” in the order.

| Task trigger | Automatically supply | Optional recipe / independent check |
| --- | --- | --- |
| Design an agent loop or handoff | Bounded tool results; explicit stop/escalation conditions; distinguish tool evidence from worker claims | Replay a denied call: does the agent surface it without retrying or claiming success? |
| Implement an MCP tool | Clear purpose, input validation, effect/authority boundary and result/error contract | Pinned Python **or** TS SDK example; discover and invoke through a client with valid and invalid input |
| Implement an MCP App | Tool contract plus host/UI boundary; keep display detail separate from model-visible results | Version-matched UI resource example; check rendering in a supporting host and useful text without UI |
| Serve an API page | Stable ordering including a unique tie-breaker, scoped continuation, bounded page | Two equal sort keys across a page boundary; verify no duplicate or omission on a fixed dataset |
| Consume a paged API | Follow the documented continuation, not the number of returned items; match stopping to the task | Three items, page size two; test the complete set and termination |
| Expose paged data to an agent | Return a useful bounded page and opaque continuation; use server-side aggregation for a count if authorized | Ask for one match vs all items: verify bounded response vs complete traversal |
| Add retry/backoff | Identify retry owner, transient failures, repeat safety and deadline; honor provider contract and inspect SDK defaults | Fake clock and scripted failures; verify transient recovery, terminal failure, and no duplicate effect |

Protocol distinction: pagination of MCP discovery operations such as `tools/list` is specified;
pagination inside a custom `search_notes` result is the tool author's application contract.
Do not wrap every tool call in retries or expose raw backend responses to the model by default.
Choose delays/attempt limits from service requirements, not from sample code.

Sources: [MCP pagination](https://modelcontextprotocol.io/specification/2025-11-25/server/utilities/pagination),
[MCP tools](https://modelcontextprotocol.io/specification/2025-11-25/server/tools),
[MCP Apps](https://modelcontextprotocol.io/extensions/apps/overview),
[AWS Builders' Library on retries](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/),
[Anthropic's tool design and evaluation experience](https://www.anthropic.com/engineering/writing-tools-for-agents).
Pin actual target versions before authoring executable recipes. The worker need not recognize a
knowledge gap to receive a required rule: select it from the assignment. For optional how-to
help, index by ordinary intent (“force a second page”, “return a list without filling context”).
In a development fixture compare rule-only vs rule plus recipe using the same independent test.

### AWS service-specific decisions: ECS under load as the first example

Place workload guidance under AWS/ECS, not in generic Terraform/OpenTofu style. Route a change to
ECS scaling to the workload decision plus the matching provider/engine recipe; an unrelated HCL
change gets neither. Distinguish an HTTP service from a queue worker, and service task count from
available cluster capacity. Candidate cards: task sizing from measured bottlenecks; scaling
signal and latency/backlog objective; startup/readiness and rollout headroom; downstream capacity
(e.g., total database connections as task count grows). Load only the relevant decision.

Example: a queue worker misses its processing deadline while CPU stays low. Before adding tasks,
check arrival vs completion rate, oldest-message age and downstream saturation. If consumers
are the bottleneck, backlog per running task is a candidate scaling signal; if the database is
saturated, adding consumers may amplify the problem. No universal CPU target, task count or cooldown.
A plan fixture can verify intended settings; it cannot establish actual throughput or latency.
Use representative load in an authorized pre-production environment for a capacity claim.
See [AWS ECS scaling and load-test guidance](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/capacity-autoscaling-best-practice.html).

## First authored baseline

The existing library was extended in place: one unchanged active architecture card, 40 draft
cards (including three revised original IDs). See the [portable index](../../norms/INDEX.md)
and [decision ledger](../research/norm-decision-ledger.md). The implemented catalog is local,
case-insensitive literal metadata lookup with five results per page, not semantic routing or a
tokenizer-enforced limit. The exact area selector previews a body directly; only explicitly
requested on-demand examples expand that view. Directory links are optional human navigation.
Automatic package discovery, attempt-specific injection receipts and held-out model trials remain
separate milestones. Existing target-owned files are not silently migrated to the new content.

Follow-up: authored 11 additional on-demand worked recipes and enriched the existing MCP probe.
The CLI can now browse one hop with `catalog --neighbors`. For example, input validation in a
Python API does not *require* parallelism. Keep optional links to async I/O, bounded independent
reads and CPU-bound work; only fetch the code for the decision actually facing the worker.
The ledger records each source and the check that could falsify its application. Discoverability
via CLI is tested separately from actual worker discovery or SDK compatibility.

### Human topic indexes and inline examples

Group by ecosystem when several independently selectable decisions have accumulated. The first
topic indexes cover LangChain (agent construction, memory/resume, evaluation), MCP, ECS and S3.
Keep existing card paths and IDs stable; link rather than relocate a vendored card. Do not create
empty layers or one folder per noun. A worker with an exact area goes straight to its card; a
keyword search can still skip all indexes. The directory hierarchy does not create graph edges.
Use a short inline example when it resolves ambiguity, a separate recipe for optional extended
setup, and no illustrative default that looks like a mandatory configuration value.
