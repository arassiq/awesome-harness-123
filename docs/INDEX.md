# Documentation index

## Start here

- `design/roadmap-and-model-evaluation.md` — current implementation milestone, delegation readiness,
  remaining work, and proposed role-specific Go evaluation protocol.
- `design/harness-foundations.md` — problem statement, principles, research, and staged methodology.
- `design/agent-coordination-architecture.md` — working architecture discussion mirrored from chat;
  proposals remain unaccepted until explicitly reviewed.
- `runbook/README.md` — commands, expected effects, and troubleshooting.

## Design and specifications

- `design/project-structure.md` — current package assessment, proposed subpackages, migration checks,
  and sources; no code moves performed.
- `design/isolation-and-eval-baseline.md` — worktree/container implementation and three-arm eval plan.
- `design/filesystem-enforcement.md` — proposed worker access boundary, backend choices,
  and enforcement acceptance tests; discussion draft, not implemented policy.
- `design/worker-report-boundary.md` — existing report checks, parser/evidence hardening gaps,
  and investigation needed before scoped tool auto-approval.
- `design/permission-denial-recovery.md` — proposed observable capability escalation and recovery,
  separate from generic worker failure; not implemented policy.
- `design/observability-contract.md` — current evidence/event/view boundaries and proposed unified
  harness event channel; discussion draft.

- `specs/tool-registry.md` — the canonical-schema boundary and adapter model.
- `specs/norm-library.md` — bounded coding norms, deterministic selection, and portable vendoring.
- `specs/cliff-compaction.md` — deterministic Cliff core and runtime-adapter obligations.
- `specs/coordination-v1.md` — experimental CLI coordination, live-trial evidence, and limitations.
- `../schemas/tool-registry.schema.json` — machine-readable tool definition contract.

## Research

- [Norm decision ledger](research/norm-decision-ledger.md) — why each norm exists, what is
  implemented versus proposed, and how to audit effectiveness.

- `research/opencode-go-model-matrix.md` — screenshot inventory, primary-source benchmark/size
  evidence, native effort controls, mapping gaps, and proposed evaluation protocol.
- `research/cache-controls.md` — provider cache controls and Codex app/CLI limitations.
- `research/opencode-approval-controls.md` — installed auto-approval support and tool-executing server boundary.
- `research/session-continuation-trial.md` — live two-turn evidence, wrong-checkout failure,
  and workspace regression checks.
- `research/handoff-smoke-eval.md` — measured three-route setup pilot, not a cost winner.
- `research/isolation-audit.md` — current implementation evidence and remaining audit findings.

- `research/local-knowledge-rag.md` — local knowledge retrieval, code norms, personal notes, and
  graph-assisted RAG research direction.
- `research/tool-use-optimization.md` — planned OpenCode tool-use experiments.
- `research/opencode-cliff-adapter.md` — Cliff/OpenCode integration evidence and safety gates.
- `research/agent-coordination-context.md` — bounded agent communication, deterministic
  verification, and stale-safe repository navigation.

## Evaluation

- `../evals/README.md` — case and result conventions.
