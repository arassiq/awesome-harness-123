# Session continuation and workspace correctness

Status: Direct live continuation demonstrated; filesystem containment and cost advantage unproven.

## Problem

A follow-up must resume the intended OpenCode conversation against the same assignment and
checkout. A separate Git worktree provides a separate checkout, not a filesystem sandbox.

## Observed failure

The initial disposable trial (`087765746d0a4583bf2d2d82ca097d10`) reported success but failed
independent acceptance verification. The worker edited the harness's original note-search fixture
instead of its assigned worktree. Those specific fixture edits were restored; failed trial
artifacts remain local and unaccepted.

The child process had the correct `cwd`, but inherited `PWD` pointing at the manager checkout.
Its prompt also lacked an explicit assigned-workspace path. Stale `PWD` is a suspected contributor,
not a proven sole cause: both environment and prompt were corrected before the next trial.

## Correction and live result

Worker launch now aligns `cwd` and `PWD`, and the prompt names the assigned checkout explicitly.
The corrected task `9e6dd1fce5fa4e91b9c4f9d955b5ca84`, using
`opencode-go/deepseek-v4.1-flash`, retained one session and attempt across two turns:

- Attempt: `b111b063c803499e828803828fe2d88e`.
- Session: `ses_dcf909406ffehyfUzgwHa5aVLi`.
- Initial verification: `70daaf0f6c194e9ab7f254f8d80fd7d0`, three cases passed.
- Follow-up verification: `5523fece06094bdd895e29e6749213ea`, three cases passed.

Acceptance exercised the public note-search CLI, recursive Markdown matching, no-match behavior,
and Unicode case folding. Only the worker's `notes.py` changed. The original source fixture stayed
unchanged. Manager review accepted the task after inspecting the diff and verification evidence.

Local evidence is under `.harness/runs/session-trial-20261130-workspace/`. Its `result.json` is a
pre-review snapshot; the task ledger contains the later acceptance. Raw artifacts are not committed.

Reproduction entry point:

```bash
uv run python scripts/session_trial.py --output .harness/runs/NEW_UNIQUE_TRIAL
```

This invokes a real hosted model and may consume quota. The script never accepts work automatically.
Fixture copying excludes Python and pytest caches so generated files do not enter the source snapshot.

## Regression hardening

The same stale-`PWD` issue was present in verification subprocess setup. Verification now sets
`PWD` to its temporary source copy while preserving any Compose connection variables. A public-CLI
regression deliberately supplies stale parent `PWD`, checks the verifier's actual directory, and
confirms verification writes do not modify either source or worker checkout.

Controlled OpenCode E2E covers two-turn session continuity, separate turn artifacts and usage,
verification invalidation, wrong returned session, missing workspace, source drift, and assignment
drift. Refused continuations must not append another worker turn.

## Boundaries and next work

- Prompt and environment alignment reduce mistakes; they do not prohibit outside-checkout writes.
- Source fingerprints check content, not OS permissions or every runtime setting.
- This small task demonstrates continuity, not broad worker quality or measured cache savings.
- Nested comparison runs still have their separate permission boundary; this trial did not broaden it.
- Enforced filesystem containment needs its own runtime-specific design and approval before use.
- A fair three-route cost evaluation still needs comparable permissions and complete usage evidence.
