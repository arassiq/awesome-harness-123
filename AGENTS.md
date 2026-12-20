# Agent instructions

## Purpose

This repository builds and evaluates a portable development-agent harness. Preserve the separation between canonical policy and runtime-specific adapters.

## Working rules

- Read `docs/design/harness-foundations.md` before changing architecture.
- When looking for coding guidance or references, start at `norms/INDEX.md`, then use
  `harness norms resolve` with the task's area, language, path, and task type. Load only applicable
  norms and relevant referenced examples; do not ingest the whole library or treat drafts as active.
- Treat evals as product behavior: changes to routing, context, tools, or compaction require evidence.
- Verify behavioral changes through the user-facing end-to-end path as closely as practical. Use
  unit tests for focused coverage, but do not treat unit tests alone as sufficient product evidence.
- Keep generated interfaces derived from one canonical definition when practical.
- Prefer bounded structured outputs over long prose or raw tool dumps.
- Preserve stable schema names and ordering when cache continuity matters.
- Never commit credentials, model-provider keys, local traces containing secrets, or private source material.
- Do not autonomously modify canonical harness policy. Propose policy changes for review.

## Collaborative design workflow

- When presenting a substantive architecture or design proposal, create or update a working Markdown
  document under `docs/design/` so the user can take notes separately while using chat for questions.
- Make the document understandable without replaying the conversation: preserve the proposal,
  boundaries, diagrams, assumptions, alternatives, and current open question.
- Treat the document as a discussion draft until the user explicitly accepts a decision. Update it
  with resolved questions and changed conclusions rather than allowing chat and repository state to
  diverge.
- Do not turn a discussion draft into canonical policy or implementation authorization without the
  normal review boundary.

## Verification

For new behavior, run the relevant end-to-end test before the full suite. If an end-to-end test is
not practical, record why and provide the closest executable integration evidence.

Run before committing:

```bash
uv run ruff check .
uv run mypy src
uv run pytest
uv run harness validate
```
