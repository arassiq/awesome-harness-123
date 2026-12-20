# Research: norm delivery, context management, and recall

Checked: 2026-12-08. Research synthesis, not accepted policy or a completed local evaluation.
Primary papers and author-maintained repositories only. Several results are preprints, not settled
or independently replicated findings. Pin versions: recent revisions change inventories and conclusions.

## Bottom line

There is no demonstrated universal best strategy for our GLM/OpenCode workload. The best-supported
starting hypothesis is a small reviewed instruction layer, task-relevant procedural bundles,
explicit delivery, on-demand versioned references, and independent behavioral verification.
Manage verbose execution history separately from authoritative policy and source artifacts.

This is an engineering synthesis, not a published head-to-head demonstration that our deterministic
selector beats every retrieval approach. Do not turn a reported average skill gain into a prediction
for our five cases, nor a module-count correlation into a universal bundle-size limit.

## Most relevant papers

### 1. SkillsBench — 2026, v4

[Paper](https://arxiv.org/html/2602.12670v4),
[author project](https://www.skillsbench.ai/).

Current paper reports 87 tasks, eight domains and 18 paired model-harness configurations, with
average pass rates of 33.9% without curated skills and 50.5% with them. Focused bundles outperform
exhaustive ones in its analysis. Procedural instructions, scripts and concrete constraints are
part of the intervention, not only Markdown style advice.

Inference for us: prefer relevant operational guidance over a generic encyclopedia. Limit: domain
mix, harness behavior, bundle composition and differing baselines prevent projecting that gain onto
GLM/OpenCode. High invocation rates did not guarantee resolution; retrieval was not universally the
bottleneck. Author-reported comparisons are useful but must be read alongside the audit below.

### 2. What Does Skill Lift Actually Measure? — November 2026, v2 preprint

[Paper](https://arxiv.org/html/2611.33943v2).

The audit reports grader/prompt-definition issues in some high-lift tasks and built-in skills in
some nominal comparisons. Its reanalysis still finds aggregate gains, but cautions against treating
noisy per-task negative deltas as reliable routing decisions. Some apparent gating benefits fail
held-out checks or persist under condition-label permutation.

Inference: freeze equally complete task specifications, audit hidden grader assumptions, record
built-in guidance, and use held-out repeats. Five cases are a diagnostic pilot, not enough to infer
which norms/models should be retired. This is a recent independent critique, not a final resolution
of every SkillsBench claim; preserve protocol differences rather than mixing its figures with v4.

### 3. Evaluating AGENTS.md — September 2026 revision, v3

[Paper](https://arxiv.org/html/2602.11988v3).

On SWE-bench and CTXbench, context files do not significantly improve task success in the tested
settings and increase execution cost. Agents generally follow the instructions; generic repository
overviews do not supply the expected benefit. Developer files outperform generated files without
establishing a general significant improvement over no file.

Inference: emphasize unique project constraints, necessary commands and nonstandard conventions;
avoid restating what source/README already supplies. This does not show that normative requirements
are worthless: success on an issue benchmark and compliance with a project's policy are distinct
outcomes. The experiment is not a direct comparison of our scoped norm resolver and a giant file.

### 4. When Instructions Multiply — Findings of EMNLP 2025

[Peer-reviewed paper](https://aclanthology.org/2025.findings-emnlp.896/).

ManyIFEval and StyleMBPP vary instruction counts for text and code generation, with programmatic
verification. Performance degrades as constraints accumulate in the evaluated models.
Inference: measure individual-rule adherence and all-required-rules adherence, not just functional
tests. Limit: small programming problems/style constraints are not repository engineering, and the
paper supplies no universally safe number of norms for current hosted models.

### 5. IFScale — July 2025 preprint

[Paper](https://arxiv.org/abs/2507.11538).

Tests dense keyword-inclusion constraints on business-report generation across 20 models and finds
degradation and ordering effects. Supports treating instruction density as a variable to measure.
It does not establish a coding-norm token budget, arbitrary chunk length or context-percent cutoff.

### 6. ACE: Agentic Context Engineering — 2025 / ICLR 2026, v3

[Paper](https://arxiv.org/html/2510.04618v3), [reference code](https://github.com/ace-agent/ace).

Maintains itemized playbooks and localized delta updates rather than repeatedly rewriting a whole
summary. Generator, reflector and curator roles produce structured entries; deterministic merging
preserves accumulated details. Evaluated on agent/domain workloads, not our coding-norm setup.

Inference: use stable norm IDs and reviewed amendments informed by failures. Do not adopt autonomous
canonical-policy evolution: our policy requires human approval, and updates belong between pinned
attempts, not mid-task. Useful as a curation mechanism reference, not a reason to grow every prompt.

### 7. The Complexity Trap — October 2025 revision, v3

[Paper](https://arxiv.org/html/2508.21433v3),
[author code/data entry point](https://github.com/JetBrains-Research/the-complexity-trap).

Within SWE-agent/SWE-bench Verified across five model configurations, simple observation masking
roughly halves raw-agent cost while matching or sometimes exceeding LLM-summary solve rates.
Initial OpenHands evidence and a hybrid strategy are also reported.

Inference: control bulky tool observations before adding a summarization model to everything.
Limit: results depend on window/scaffold/workload; masking recoverable output is not permission
to remove required policy, pending constraints, or the only evidence supporting an unresolved issue.

### 8. CliffCompaction — September 2026, v1 preprint

[Paper](https://arxiv.org/abs/2609.26779v1).

Drops/truncates original content rather than rewriting it, and does not recursively compact prior
compactions. Reports coding-agent cost/quality benefits in its evaluated protocols.
Relevant to execution history, not proof of norm discovery or norm compliance. Reproduce against
native compaction and masking with cache accounting. The paper does not justify a universal 60%
trigger; current active OpenCode integration is still a separate implementation gate in this repo.

### 9. NoLiMa — ICML 2025, v3

[Paper](https://arxiv.org/abs/2502.05167v3).

Evaluates long-context retrieval with minimal literal overlap and finds marked degradation as
context grows. Inference: test paraphrased task-to-norm matches and distractors, not just exact norm
names. Limit: synthetic retrieval is not coding-agent performance, and published context capacity
does not establish effective recall or a best compaction percentage for GLM.

### 10. LongMemEval — ICLR 2025, v2

[Paper](https://arxiv.org/abs/2410.10813v2),
[author code](https://github.com/xiaowu0162/LongMemEval).

Studies extraction, multi-session/temporal reasoning, updates and abstention. Its experiments
motivate decomposition, retrieval metadata and separating indexing/retrieval/reading.
Inference: test outdated norms, version identity and missing evidence, not only finding one
unchanged sentence. Limit: conversational recall is not compliance with engineering policy.

### 11. EvalMem — November 2026 revision, v2 preprint

[Paper](https://arxiv.org/abs/2609.22231v2).

Separates encoding, retrieval and generation diagnoses, including generation from oracle evidence.
Directly useful as a conceptual reference for the user's oracle proposal. Its evidence-assisted
diagnostic search is not a production retrieval setting: it can use source evidence unavailable
to a normal agent. Do not report that diagnostic recall as ordinary retriever recall.

Inference: ask whether an approved rule exists, was selected/delivered, and was followed when
supplied. This adapts a memory-QA method; it is not a validated coding-norm evaluator as published.

## Additional reusable libraries/tools

### Context Hub — strongest fit to inspect for our local-first reference layer

[Author repository](https://github.com/andrewyng/context-hub).

Provides curated versioned Markdown docs, language variants, CLI search/fetch and incremental
reference fetching. Local annotations persist but are excluded by default and treated as untrusted
when included. Useful reference-layer design; not a substitute for project authority or evidence
of improved accuracy in our harness. Verify exact library/version coverage before selection.

### Context7 — optional broader external documentation retrieval

[Publisher repository](https://github.com/upstash/context7).

Offers library-ID resolution and version-specific documentation through CLI/skills or MCP. Good
candidate when upstream API details are missing locally; not canonical norms. Need coverage, output
bound, privacy/network and version-pinning evaluation. Do not enable its broad auto-use suggestion
as policy without review. Its claims of avoiding hallucinated APIs are not a reliability guarantee.

### ACE reference implementation — curation experiment, not initial runtime dependency

Use the paper-linked code above to understand structured playbook updates. If trialed, keep agent
lessons separate from approved norms, require evidence and human promotion, and freeze assignments.

### SkillsBench — evaluation reference, not a norm library

Inspect paired-run/verifier layout and its audit, rather than bulk-importing skills or scored task
answers. Preserve independent prompt/constraint completeness and hidden verification boundaries.

## Recommended starting strategy and alternatives

Our best engineering hypothesis is: stable small root instructions; deterministic delivery of
reviewed task-relevant normative rules; on-demand versioned recipes/API docs; exact durable sources
with IDs/hashes; bounded tool observations; independent behavior checks. Maintain atomic decisions
with enough rationale/prerequisites to stand alone, not arbitrary fixed-size document slices.

Alternative: only a lightweight index plus autonomous retrieval. Lower initial input, but discovery
and scope selection become model responsibilities. Test it rather than assume it loses: SkillsBench
shows discovery is not always the failure point, unlike the earlier Vercel Next.js delivery study.

Alternative: full policy corpus in every prompt. Simple delivery, but instruction density, irrelevance,
duplicate documentation and policy conflicts can increase cost or interfere. Keep as an offline
comparison for fixture norms, never remove safety/authority requirements to create a baseline.

No inspected result establishes graph RAG as superior for our small policy library. Keep typed
prerequisites and scoped selection first; evaluate semantic/hierarchical search if measured recall
gaps require it. This is a scope/complexity judgment, not proof graphs never help.

## Minimal experiment implications

Hold task, model/runtime, source, tools, permissions and verification fixed. Compare task-norm
delivery separately from direct-versus-coordinator effects; do not multiply all arms immediately.
Candidate norm conditions are full fixture bundle, scoped supplied bundle, and index-based discovery.
An oracle supplies the approved applicable rules; oracle tool calls are a further diagnostic factor,
not something to mix in and attribute all improvement to retrieval.

Measure required-rule recall, irrelevant guidance, delivery/read evidence, rule compliance, task
acceptance, manager/worker cost and cache usage separately. Include paraphrases, irrelevant rules,
superseded guidance, conflicts and a long-session/recovery case. A rule citation is not compliance.
After compaction, required policy must still be available and recoverable references must retain
identity. Do not rewrite or silently upgrade approved policy mid-attempt.

There is no evidence here for universal chunk sizes, TTLs, retry budgets, a fixed number of modules,
or a context-fill percentage. Tune with development fixtures; freeze scored cases before measurement.
