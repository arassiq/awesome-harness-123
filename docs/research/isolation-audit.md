# Isolation and verification audit

Status: Initial audit of the implemented baseline, not a production security assessment.

## Executable evidence

- Public CLI handoff tests exercise source snapshots, detached per-attempt worktrees, bounded
  reports, independent verification, and review gating.
- A retry-isolation test leaves the source checkout unchanged, creates two distinct attempt
  worktrees, mutates the older checkout after retry, and verifies that the current attempt's bytes
  are unchanged. Branch/index status in the original checkout is preserved.
- Real opt-in Docker E2E tests exercise PostgreSQL SQL insert/select and LocalStack SQS
  create/send/receive through standard service clients. Independent verification records two
  passing cases and project-scoped cleanup.
- A deliberately unhealthy PostgreSQL fixture produces `infrastructure_failed`, never executes
  acceptance tests, and still removes the generated Compose project.
- Existing tests cover dispatch interruption, ambiguous launch, explicit reconciliation, scope
  violation, missing reports, and stale source rejection.

## Scope and remaining findings

Per-attempt worktrees prevent same-checkout edits; they share Git objects and do not provide OS or
network sandboxing. Worktrees and snapshot objects are retained for review. Explicit cleanup and
promotion to the user's branch remain future operations. No worker result is automatically merged.

Compose isolation uses fresh project names, generated private networks, explicit healthchecks,
versioned images, and no host ports/mounts or external shared resources. This avoids a mutable
shared-instance reservation queue for the supported adapter. It is not a queue for existing shared
PostgreSQL/LocalStack services and does not police all possible worker shell access.

Cleanup is attempted after setup failure, assertion failure, or report parsing failure. Diagnostic
capture exceptions do not skip the cleanup attempt. A hard process kill can still leave resources;
operators need the manifest's project identity for reconciliation. General restart recovery and
garbage collection are unfinished.

Verification captures source bytes into a temporary directory. It inherits host tools/environment;
dependency installations and remote service versions are not hermetic. Container image evidence
is recorded, but mutable tags should ultimately be pinned to digests for strict reproduction.

Manager review still owns acceptance validity. Structural report validation and passing tests do
not prove all natural-language requirements. Claims/references are not yet resolved through a
general artifact registry. Logs may contain secrets and are kept private; automatic redaction is
not implemented.

The cost pilot exposed a separate execution-access issue: Codex cannot launch OpenCode in its
default sandbox because OpenCode writes to private local runtime directories. A proposed broad
directory grant was denied by automatic approval review. No grant was applied. Resolve permission
scope explicitly before retrying that comparison; do not hide the failure in cost conclusions.

## Next audit gates

1. Review source diffs and the current work-order/environment contracts with the user.
2. Resolve nested-runtime permissions and run successful comparable live eval arms.
3. Add explicit runtime-session binding and a measured two-turn continuation.
4. Review retained worktree/container cleanup and interrupted verification recovery.
5. Expand representative task coverage before claiming lower cost or reliability improvements.
