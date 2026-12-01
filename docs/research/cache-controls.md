# Cache lifetime investigation

Status: Documented controls and limitations; global settings unchanged.

## OpenCode 2.2.1

The installed runtime supports explicit `run --session ID`, `--continue`, and `--fork` flags.
Use an explicit task/workspace/session binding rather than implicit last-session selection in a
concurrent harness. The adapter records session IDs and observable usage from JSON step events,
and now supports explicitly bound follow-ups in the same attempt/workspace. Controlled-runtime
E2E coverage and a direct live two-turn continuation trial pass. The latter retained the exact
session, attempt, and workspace, with three acceptance cases passing after each turn. See
[the trial record](session-continuation-trial.md). Cache retention and comparative cost remain
unestablished; this was not a controlled cache-lifetime experiment.

Current [model documentation](https://opencode.ai/docs/models/#cache-lifetime) supports requesting
provider/model TTL using `settings.cache.ttl`. A documented Anthropic example is:

```json
{
  "providers": {
    "anthropic": {
      "settings": {"cache": {"ttl": "1h"}}
    }
  }
}
```

This is an example for that provider, not a setting to copy into DeepSeek/OpenCode Go without
testing its route. Supported values and pricing depend on the provider. Current documentation
states OpenCode does not send a lifetime by default; the provider's default applies. A requested
TTL is not proof that a gateway honored it or that a subsequent request hit the cache.

[Session warming](https://opencode.ai/docs/warming/) is disabled by default and sends real model
requests. It can incur charges and quota use. Current documentation supports a top-level warming
object with duration/interval and provider/model overrides. The process/server must remain available;
do not assume warming continues after a private standalone process exits. Do not enable it globally
as part of the pilot: it changes cost and would contaminate the comparison.

## Codex CLI/app

Inspected Codex CLI 0.172.0 help, relevant local config keys, current
[configuration reference](https://developers.openai.com/codex/config-reference/), and
[public config schema](https://github.com/openai/codex/blob/main/codex-rs/core/config.schema.json).
No documented user-facing prompt-cache TTL control was identified. Do not add an invented TOML
key or promise that this running app conversation's retention was extended.

The [Responses API guide](https://developers.openai.com/api/docs/guides/prompt-caching) documents
model-dependent controls: newer models can request `prompt_cache_options.ttl`, including longer
retention with different write pricing; supported earlier models use `prompt_cache_retention`.
Those API controls do not establish that a ChatGPT-authenticated Codex app/CLI exposes the same
configuration. The current CLI is ChatGPT-authenticated. No API keys were inspected or changed.

## Follow-up experiment

Measure a two-turn continuation with explicit session identity and fixed source/configuration,
then a longer-gap follow-up. Record provider/model, timing, cached-input and cache-write usage,
total input/output, and any warming requests. Compare billed/estimated cost separately from
subscription quota use. A local server restart, conversation continuation, and provider cache
reuse are separate mechanisms. Avoid keeping a live model busy solely to manufacture a hit.
