# OpenCode Go: candidate models, public evidence, and effort evaluation

Status: Initial research matrix, not a routing policy or a completed benchmark.
Checked: 2026-12-03. Inventory comes from the user's screenshot, not an assumed complete catalog.

## Questions this document answers

Which visible models have useful public engineering evidence? Which reasoning controls are
documented? What must we verify before comparing them through this harness?

Evaluate **model snapshot + effort/variant + runtime/harness + task**, not a display name alone.
Native lab capabilities below are not proof that the OpenCode Go route forwards every option.
No paid model experiment or privacy-setting change was performed for this research.

## 1. Inventory from the screenshot

All 23 visible labels are preserved below. “Pending” means unverified in this pass, not unsupported
or poor quality. Exact Go IDs, available variants, rate cards, context/output limits, and eligibility
must be captured from the effective catalog before inference. Do not construct IDs from labels.

| Visible label | Primary evidence found / identity caution | Native reasoning evidence; Go mapping pending |
| --- | --- | --- |
| Beam Contributor | Go listing; underlying checkpoint/public model card not established here | Pending |
| Iceman Contributor Free | Go listing; underlying checkpoint/public model card not established here | Pending |
| Step 5 | [StepFun release](https://www.stepfun.com/step-5/); distinguish final release from Step 5 Preview | Pending |
| Hy4 flash | [Tencent card](https://huggingface.co/tencent/Hy4-flash); practical task/cost and public-benchmark evidence | `high` default / `no_think` |
| Qwen4 Max | [Alibaba release](https://qwen.ai/blog?id=qwen4-max); official [press release](https://data.alibabagroup.com/ecms-files/1532295521/cecc5998-4c9c-4267-9e18-dafbfe2aa10f/%5BPress%20Release%5D%20Alibaba%20Unveils%20Qwen4-Max.pdf) discusses High-effort cost comparison | Full effort set/default pending |
| Hy4 | [Tencent card](https://huggingface.co/tencent/Hy4); do not substitute preview or base scores | `high` default / `no_think` |
| LongCat-2.5 | [Meituan card](https://huggingface.co/meituan-longcat/LongCat-2.5) | Pending |
| Claude Haiku 5.5 | [Anthropic release](https://www.anthropic.com/claude-haiku-5-5), [API overview](https://platform.claude.com/docs/en/models/haiku-5-5/overview) | Adaptive thinking; native default effort `medium`; confirm supported Go variants |
| MiMo-V2.6-Pro | [Xiaomi Pro-RL card/report](https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Pro-RL); verify served Pro alias/checkpoint mapping | Pending |
| MiMo-V2.6-Flash | [Xiaomi Flash-RL card/report](https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Flash-RL); verify served Flash alias/checkpoint mapping | Pending |
| Grok 4.7 | [Lab release](https://x.ai/news/grok-4-7), [API docs](https://docs.x.ai/developers/models/grok-4.7); distinguish Fast serving from a new checkpoint | Release comparison uses xHigh; complete native/Go controls pending |
| Muse Spark 1.3 Contributor | [Meta release](https://research.meta.ai/blog/introducing-muse-spark-1-3); Contributor endpoint identity/terms need verification | Pending; don't map Muse product modes automatically |
| Hy4 preview | Preview is a separate candidate; final Hy4 results are not exact evidence for it | Pending |
| GLM-5.3-Flash | [Z.ai card](https://huggingface.co/zai-org/GLM-5.3-Flash) | `low`, `high`, `max`; native default `max` |
| Qwen3.8 Flash | Qwen's [Omni release comparison](https://qwen.ai/blog?id=qwen3.8-omni-flash) includes this text model; do not substitute Omni-Flash or Flash-Next | Exact snapshot/controls pending |
| GLM-5.3 | [Z.ai card](https://huggingface.co/zai-org/GLM-5.3) with benchmark-specific protocol notes | `low`, `high`, `max`; native default `max` |
| Muse Spark 1.2 Contributor | Meta [research index](https://ai.meta.com/research/) links the 1.2 release; Contributor mapping remains unverified | Pending |
| Qwen3.8 Max | [Qwen release](https://qwen.ai/blog?id=qwen3.8); pin release/snapshot, not just family | Pending |
| Kimi K3 | [Moonshot card](https://huggingface.co/moonshotai/Kimi-K3), [technical report](https://arxiv.org/abs/2607.24653) | `low`, `high`, `max`; native default `max`, thinking always on |
| GPT-5.6 Luna | [OpenAI model docs](https://developers.openai.com/api/docs/models/gpt-5.6-luna); distinguish API snapshot from later ChatGPT updates | `none`, `low`, `medium`, `high`, `xhigh`, `max`; native default `medium` |
| Hy3 | [Tencent card](https://huggingface.co/tencent/Hy3); final and preview are distinct | Pending |
| Qwen3.7 Plus | [Qwen 3.7 release](https://qwen.ai/blog?id=qwen3.7&locale=en); verify exact Plus deployment | Pending |
| MiniMax-M3 | [MiniMax card](https://huggingface.co/MiniMaxAI/MiniMax-M3), [release](https://www.minimax.io/blog/minimax-m3) | Native `thinking`: `enabled`, `adaptive`, `disabled`; not a low/high scale |

### Identity and data-policy gates

Do not infer private/anonymous model identity from rumors, an arena alias, or a Contributor suffix.
The [Go documentation](https://opencode.ai/docs/console/go/) describes model-specific privacy and
region requirements, including Contributor endpoints. Keep model training/retention terms as an
explicit eligibility gate before using real source code. Screenshot visibility is not authorization
to change privacy settings or send private material. Begin with disposable public/synthetic tasks.

DeepSeek V4.1 Flash is our previously exercised control but is not visible in this screenshot.
Do not silently insert it into the supplied inventory or infer that it has been removed entirely.
Confirm availability if retaining it as a local baseline.

## 2. Public measurements already found

These are source-reported results, **not our own OpenCode Go measurements and not an apples-to-apples
leaderboard**. Preserve benchmark revision, harness, effort, sampling, context, and limits with
each number. A lab's comparison of another lab's model is not an independent replication.

| Candidate | Public result | Protocol / interpretation |
| --- | --- | --- |
| GLM-5.3 | Terminal-Bench 2.1: 88.2; DeepSWE v1.1: 66.9 | Z.ai card: Claude Code 2.1.207 for TB2.1; mini-SWE-agent for DeepSWE. Different harnesses, not an OpenCode result. [Source](https://huggingface.co/zai-org/GLM-5.3) |
| Kimi K3 | Terminal-Bench 2.1: 88.3 | Card reports max effort and Kimi Code; comparison models use other harnesses. Do not rank it above GLM from the 0.1 difference. [Source](https://huggingface.co/moonshotai/Kimi-K3) |
| MiniMax-M3 | SWE-bench Pro: 59.0%; Terminal-Bench 2.1: 66.0% | Developer release measurements, not the same task suite/configuration as every other row. [Source](https://www.minimax.io/blog/minimax-m3) |
| MiMo-V2.6 Pro / Flash | DeepSWE v1.1: 71.9 / 67.9 | Developer card for the RL checkpoints; confirm Go aliases and technical-report conditions before comparison. [Source](https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Pro-RL) |
| Claude Haiku 5.5 | Terminal-Bench 4.0: 39.2% | Different benchmark version from TB2.1; consult linked system card for configuration. [Source](https://www.anthropic.com/claude-haiku-5-5) |
| Step 5 | Developer reports 53% fewer output tokens and 36% lower weighted cost/task than Step 5 Preview on its stated comparison | Relative to its predecessor, not every other Go model; workload and rates matter. [Source](https://www.stepfun.com/step-5/) |
| Hy4 flash | Developer evaluates task quality, cost, and latency on WorkIndex and a user study, alongside public agent tests | Internal productivity workload is informative but not a coding-worker ranking. [Source](https://huggingface.co/tencent/Hy4-flash) |

Pending extraction: benchmark-level records for the remaining candidates, independent evaluations,
error bars/trials where available, exact Go price/allowance metadata, and runnable effort mappings.
Do not fill gaps with guessed scores, parameters, or provider IDs. Some official blogs were
JavaScript-only in the reader; author-owned model cards provided better extractable evidence.

## 3. Size: useful metadata, not a cost ranking

Native cards report the following. Serving limits/quantization through Go remain unverified.

| Model/checkpoint | Total / active parameters | Native context evidence | Source |
| --- | --- | --- | --- |
| Hy4 flash | Approx. 220B / 12B headline; detailed table separates Engram, vision, and drafter | 1M | [Tencent](https://huggingface.co/tencent/Hy4-flash) |
| GLM-5.3-Flash | 320B / 18B | Not extracted in this pass | [Z.ai](https://huggingface.co/zai-org/GLM-5.3-Flash) |
| MiMo-V2.6-Flash-RL | 309B / 15B | 1M | [Xiaomi](https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Flash-RL) |
| MiMo-V2.6-Pro-RL | 1.02T / 42B | 1M | [Xiaomi](https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Pro-RL) |
| MiniMax-M3 | Approx. 428B / 23B | 1M | [MiniMax](https://huggingface.co/MiniMaxAI/MiniMax-M3) |
| LongCat-2.5 | 1.6T / approx. 48B | Not extracted in this pass | [Meituan](https://huggingface.co/meituan-longcat/LongCat-2.5) |
| Qwen3.8-Max | 2.4T / 95B | Not extracted in this pass | [Qwen](https://qwen.ai/blog?id=qwen3.8) |
| Kimi K3 | 2.8T / 104B | 1,048,576 | [Moonshot](https://huggingface.co/moonshotai/Kimi-K3) |

Do not equate active parameters with total model memory or compare self-hosted decode speed with
hosted end-to-end task latency. Small active count does not establish better quota efficiency or
better task quality. Closed-model parameter counts remain unknown unless the developer publishes them.

## 4. Effort must be an experimental axis

[OpenCode's model documentation](https://opencode.ai/docs/models#variants) says variants come from
the selected catalog entry. An unsupported variant fails resolution. A name such as `high` is not
a standardized amount of compute across models. Native controls above must be mapped and verified
on the actual Go route, not assumed from a similarly named direct API.

Proposed protocol:

1. Record catalog model ID/version and offered variants; distinguish omitted/provider default
   from an explicitly requested effort. Defaults are not equal across candidates.
2. Record requested variant plus the effective provider request settings where observable, without
   logging credentials or private reasoning. If forwarding cannot be verified, label that unknown.
3. Start with the documented default and one supported alternate appropriate to the task. Expand
   the effort sweep only where the pilot shows a quality/cost tradeoff. Do not test unsupported
   low/medium/high combinations simply to make the grid rectangular.
4. Fix tool/norm profiles, context strategy, tests, and source snapshot. Keep provider-specific
   required sampling rules; record differences rather than forcing invalid common settings.
5. Measure successful outcomes, total input/output/reasoning accounting, cache usage, latency,
   denials/escalations, and allowance consumed. Include failed attempts and manager intervention.
6. Compare model-effort configurations by role and show the quality/cost/latency frontier. A larger
   model at moderate effort may beat a smaller model at maximum effort; that is a hypothesis to test.

GLM's documented handling of unrecognized effort values is especially important: it can fall back
to max. A misspelled or untranslated setting must not be labeled a measured low-effort run.
Kimi's preserved-reasoning-history requirement also needs compatibility checks before Cliff
experiments; do not confuse our policy on retaining reasoning with that model's protocol requirements.

## 5. Papers and benchmark specifications to use

- [Kimi K3: Open Frontier Intelligence](https://arxiv.org/abs/2607.24653), 2026. Model/report evidence
  with detailed benchmark protocol; does not demonstrate our Go/OpenCode configuration.
- [MiMo-V2.6 technical report](https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Pro-RL/blob/main/MiMo_V2_6_technical_report.pdf),
  linked from Xiaomi's card. Useful next reading for training and evaluation conditions; the full
  PDF has not yet been audited here, so no PDF-specific conclusions are claimed.
- [MiniMax Sparse Attention](https://arxiv.org/abs/2606.13392), 2026. Explains a model-architecture
  mechanism, not proof of hosted Go pricing or universal task superiority.
- [Terminal-Bench](https://arxiv.org/abs/2601.11868), 2026. Terminal-workflow evaluation; use the
  exact benchmark revision rather than merge 2.0/2.1/3.0/4.0 scores.
- [SWE-bench](https://arxiv.org/abs/2310.06770), 2023/ICLR 2024. Issue-resolution task design;
  Verified, Pro, Multilingual, and other suites are distinct, not interchangeable score columns.
- [Berkeley Function Calling Leaderboard](https://sky.cs.berkeley.edu/project/berkeley-function-calling-leaderboard/)
  and [BFCL paper](https://openreview.net/pdf?id=2GmDdhBdDk). Tool selection/arguments and multi-turn
  correctness; not a substitute for code quality and independent integration verification.
- [Scaling LLM Test-Time Compute Optimally](https://arxiv.org/abs/2408.03314), 2024. Motivation to
  evaluate inference compute allocation jointly with model choice; its experimental conditions do
  not establish optimal effort settings for our coding agents.

External scores screen candidates; our local tasks decide routing. Include correct refusal and
denial recovery, evidence-grounded reports, and continuation/context behavior, not only issue solving.

## 6. Cost and quota remain separate

Use dated [Go terms](https://opencode.ai/docs/console/go/#usage-limits), the exact model rate card,
and observed request allowance data where available. Do not substitute native lab API prices for
Go prices or equate provider-reported zero cost with free execution. A direct unauthenticated Go
catalog fetch returned HTTP 403 during the earlier inventory spike; a complete authenticated
catalog/price snapshot has not yet been collected.

Cross-model token counts can differ for the same text because tokenizers differ. Record both
usage and task outcomes; use each model's own rates/accounting and avoid double-counting cached
input or reasoning. Contributor/free endpoints require eligibility, privacy, rate-limit, and
availability checks even when the display price is zero. Do not enable paid overflow automatically.

## 7. Proposed first screen, not a winner list

Prioritize a small diverse screen: GLM-5.3-Flash, Hy4 flash, MiMo-V2.6-Flash, and Haiku 5.5 for
bounded work; use one stronger candidate such as GLM-5.3 or Kimi K3 as a comparison. This is our
engineering hypothesis based on distinct efficiency-oriented designs and available evidence,
not a proven ranking. Keep the full screenshot inventory for subsequent expansion. Add the
existing DeepSeek control only if still accessible and deliberately included.

Before paid runs, agree on the fixture/task mix, effort configurations, privacy eligibility,
spending/allowance cap, and number of replicates. No autonomous routing or model training follows
from this document. See `../design/roadmap-and-model-evaluation.md` for the broader run contract.
