# Three-route handoff smoke evaluation: setup findings

Status: Preliminary, incomplete cost comparison. Not evidence of router savings.

## Task and protocol

One disposable Markdown note-search CLI task: add case-insensitive content matching while
preserving recursive Markdown-only search and successful empty no-match output. All routes use
the same initial files and two fixed public-CLI acceptance tests. Each manager is a fresh Codex
CLI invocation; the first two routes request the same OpenCode Go DeepSeek Flash model. The native
route requests Codex's own subagent. Raw traces and prompts stay under ignored `.harness/runs/`.

The direct baseline requests an ordinary concise prose handoff, not a deliberately bloated raw
transcript. `scripts/handoff_eval.py` runs the routes and independently checks the resulting source.
Native delegation changes both runtime and worker model, so it is not a router-only ablation.

## Observed pilot

| Route | Acceptance | Manager input tokens | Cached portion | Manager output tokens |
| --- | --- | ---: | ---: | ---: |
| Codex + OpenCode + coordinator | Not passed: worker launch blocked | 168,679 | 158,976 | 816 |
| Codex + OpenCode, direct handoff | Not passed: worker launch blocked | 112,742 | 102,528 | 549 |
| Codex + native subagent requested | 2 tests passed | 85,521 | 77,056 | 286 |

Numbers are the CLI's reported manager-turn usage. Cached input is a subset, not an additional
amount to add to input. Native child usage is not separately reported in this stream, and its
inclusion in the totals has not been established. The manager reported native delegation and
the stream includes a collaboration wait event, but does not expose a complete child lifecycle.
The independent acceptance checks confirm the resulting behavior, not child accounting.

The OpenCode routes failed before any model execution because the nested Codex sandbox could not
write OpenCode's normal log path. Their observed tokens are spent on failed setup/diagnosis, not
successful implementation handoffs. A manager exit code of zero did not mean task success; the
independent evaluator correctly reported acceptance failure.

Automatic approval review rejected a proposed rerun granting nested agents writable access to
private OpenCode data/cache directories. No such access was granted. The proposed extra directory
flags were removed. A permissions decision or an explicitly reviewed execution architecture is
needed before a comparable rerun; do not bypass the denial indirectly.

## Cost conclusion

No complete billed-dollar totals are available. Codex uses ChatGPT authentication and OpenCode uses
a subscription. A provider-reported cost of zero is not proof that the work is free. Pricing
estimates would need actual model identity, complete parent/child usage coverage, and an explicit
rate card. No cost winner can be declared from this pilot.

Do not publish the table as a cost/performance benchmark. It is a useful setup smoke test and a
record of accounting gaps. Once permissions are resolved, rerun successful paths with pinned
models, disclose cache state and startup differences, and add replicates before broad claims.

The earlier separate OpenCode-only trial did complete the task and passed independent verification;
that validates the adapter in its host environment but is not a substitute for this comparison.
