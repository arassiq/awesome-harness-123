# Isolation and small comparative evaluation

Status: User-authorized implementation baseline. Exact performance claims require measurements.

## First two extensions

Each coding attempt receives a detached Git worktree from a captured source snapshot, including
current tracked and non-ignored untracked files. Snapshot creation uses a temporary Git index and
an unreachable commit; the original branch and index are not changed. Retain attempt worktrees
for review. A requested retry starts in another worktree using the previous attempt's captured
content. Verification/review refer to the attempt workspace rather than the original checkout.

The initial Docker adapter creates a unique Compose project per verification run. No shared
environment is reused, so a global LocalStack queue is unnecessary for this adapter. Each profile
names its Compose file and readiness timeout explicitly. Require service healthchecks; reject
fixed container names, published host ports, host mounts, privileged/host networking, and external
shared resources. Run setup, readiness, acceptance command, evidence collection, and project-scoped
cleanup. Keep setup/infrastructure, assertion, missing-report, and cleanup failures distinguishable.

This supports PostgreSQL, LocalStack, Redis, or other image-backed healthchecked services. It does
not isolate arbitrary worker shell/network actions or implement a shared-environment scheduler.
Configuration is manager-owned and copied into the pinned work order before dispatch.

## Cache investigation

OpenCode 2.2.1 supports explicit session continuation. Current documentation describes provider/model
`settings.cache.ttl` and optional warming. TTL values must be supported by the actual provider;
warming sends real requests and may cost tokens. Warming a standalone process that has exited
cannot be assumed to work. No global warming or TTL changes are made without a validated route.
DeepSeek through OpenCode Go is not assumed to accept Anthropic/OpenAI TTL values.

Codex CLI 0.172.0 help and current public config schema/reference do not expose an identified
user-facing prompt-cache TTL key. Responses API TTL controls are not proof of a Codex app setting.
We cannot set this conversation's cache lifetime through the current tools. Keep settings
investigation separate from claiming a longer cache is active.

Sources: [OpenCode cache settings](https://opencode.ai/docs/models/#cache-lifetime),
[warming](https://opencode.ai/docs/warming/),
[Codex config schema](https://github.com/openai/codex/blob/main/codex-rs/core/config.schema.json),
[OpenAI API caching](https://developers.openai.com/api/docs/guides/prompt-caching).

## Small evaluation

Compare the same disposable task and acceptance criteria across:

1. Codex manager + OpenCode worker + harness coordination.
2. Codex manager + OpenCode worker with direct CLI handoff.
3. Codex manager + its native subagent for the same task.

Keep fixture, success checks, permissions, worker model (first two arms), and manager model as
consistent as possible. State any unavoidable differences. A single task per arm is a smoke
comparison, not a statistically supported benchmark or model-quality ranking. Native delegation
changes the worker model and runtime, so it is a system comparison rather than a router ablation.

Capture runtime versions, model identity, timestamps, acceptance outcome, parent/worker usage when
observable, cached-input tokens, and any provider-reported cost. Never label unknown cost as zero.
Subscription accounting, list-price estimates, and actual billed dollars are different measures.
Full independent costs may be unavailable for this app's native subagent; report missing coverage
and withhold a total-cost winner if necessary. Byte differences are not token-cost measurements.

Record raw traces privately; produce a sanitized Markdown report suitable for user review and
later posting. Do not publish externally or commit private session material as part of the trial.
