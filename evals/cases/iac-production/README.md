# Production IaC delegation pilot

Status: **unscored development fixture**. No real AWS resources or model calls are
required to calibrate the local evaluator.

Review these artifacts before starting paid runs:

- [Shared architecture and arm prompts](../../../docs/design/iac-production-eval-prompt.md)
- [Fixed configuration inputs](inputs.json) — synthetic capacity values, not load-tested sizing.
- [Alternate input overrides](input-variant.json) — evaluator-only values to exercise parameter propagation.
- [Module contracts](interfaces.md) — stable input/output names, not fixed resource addresses.
- [Worker ownership](ownership.json) — three independent components with agreed interfaces.
- [Starter](starter/) — pinned CLI/provider; normal harness init installs the same
  tracked policy and on-demand norm library in every disposable arm and worker snapshot.
- [Trusted mock suite](acceptance.tofutest.hcl) and [calibration control](control/main.tf).
  The control is a flat, literal-value implementation for testing the grader, **not**
  a reference solution for the modular production task or a model-visible artifact.

## Protocol

The shared prompt and starter are identical for A/B/C. B and C create their three
coordinator tasks from the same snapshot before dispatch. B runs them serially;
C runs them concurrently. A implements directly. The frontier owns root composition
and review in both delegated arms. Component formatting verification is not acceptance.
Integration checks source identities and overlapping patches before any writing.
There are no automatic retries or alternate model substitutions. A failed arm is retained.

The evaluator uses a trusted local provider mirror, sanitized environment, a reviewed
HCL content identity, and independent mock plan and mock apply (in-memory state only).
OpenTofu's mock provider can assign identical computed IDs to multiple instances. The
grader derives distinct synthetic IDs and role/policy ARNs from the mock plan's resource
addresses before inspecting relationships. The grader checks the state graph without
requiring internal resource labels. It does not prove deployed authorization or networking.

**Isolation boundary:** HCL can execute provisioners, read files and load other modules.
Reviewing the source hash and stripping environment credentials are not a hard sandbox.
Run model-authored code only in an external isolated environment with no cloud credentials,
no provider access beyond the approved mirror, and no access to independent assertions or
other agents' workspaces. The current host-local prototype does not enforce that boundary.
The explicit `--isolation-confirmed` flag acknowledges operator preflight; it does not
establish isolation itself. Do not use it to bypass permissions. The trusted controls
were authored locally and have no external calls or provisioners.

## Commands

```sh
uv run python scripts/iac_production_eval.py prepare .harness/runs/iac-pilot
# Inspect .harness/runs/iac-pilot/{frontier,sequential,parallel}/prompt.md
# After verified external isolation/model/runtime preflight:
uv run python scripts/iac_production_eval.py run-manager .harness/runs/iac-pilot frontier \
  --model <verified-frontier-id> --isolation-confirmed
uv run python scripts/iac_production_eval.py run-manager .harness/runs/iac-pilot sequential \
  --model <verified-frontier-id> --worker-model opencode-go/deepseek-v4.1-flash \
  --isolation-confirmed
# Repeat with parallel in place of sequential.
# Review exact candidate HCL before deriving its identity.
uv run python scripts/iac_production_eval.py identity .harness/runs/iac-pilot/frontier/workspace
uv run python scripts/iac_production_eval.py grade .harness/runs/iac-pilot/frontier/workspace \
  .harness/runs/iac-pilot/frontier/grade --reviewed-sha <reviewed-hash> \
  --mirror <trusted-local-provider-mirror> --isolation-confirmed
# Repeat with grade-variant as the output and add --variant; use the same reviewed hash.
uv run python scripts/iac_production_eval.py report .harness/runs/iac-pilot
```

The runner retains prompts, raw manager events, worker ledger/artifacts, source hashes,
timings, reported token categories and grade results under ignored `.harness/runs/`.
Manager time includes worker time in B/C; it must not be added to worker duration.
Provider-reported costs are not billed dollars. Missing usage is unknown, and final
acceptance remains unset until all independent checks and review are complete.

## Calibration evidence (2026-12-20)

- OpenTofu 1.13.11 and AWS 5.100.0. The signed provider archive was downloaded to
  `.harness/runs/iac-production-provider-mirror/`. The sandbox denied the provider
  subprocess handshake; the trusted controls were subsequently run with approved
  host execution, stripped environment credentials, and the AWS mock provider.
- Real control: formatting, initialization, validation, mock plan/apply and all 24
  preliminary semantic checks passed (`control-grade-host-v3/result.json`).
- Real negative control: public database and added `s3:DeleteObject` permission;
  initialization/validation/mock plan/apply passed but the two corresponding checks
  failed (`negative-grade/result.json`). Both outputs are under
  `.harness/runs/iac-production-dev-20261220/`.
- The parameterized flat control passed all 24 checks for both primary and alternate
  input sets (`control-inputs-primary/result.json`, `control-inputs-variant/result.json`).
  The alternate set changes API port, task size, scaling values and retention values.
  The earlier literal-value control fails seven affected checks under the alternate
  input set, despite a successful mock execution (`hardcoded-variant-grade/result.json`).
- Scripted worker integration tests use the real coordinator, worktrees, SQLite ledger
  and formatting checks for both schedules without hosted models. The local providerless
  control also exercises the actual `tofu test -verbose -json` state format.
- Installed OpenCode catalog includes `opencode-go/deepseek-v4.1-flash`; the local cached
  Codex catalog lists `gpt-6.2-sol` and medium effort. Actual authenticated runtime/effort
  binding still requires verification. Neither hosted model has been invoked in this pilot.
- Focused IaC plus coordinator tests: 10 passed. Repository lint, mypy and harness
  validation passed. Full pytest: 100 passed, two skipped, four failures in the existing
  denial-ledger tests expecting events and `ingest_runtime_observations` not present in
  the coordinator. No denial-observation implementation was changed by this pilot.
- Docker daemon is reachable on the host (Linux ARM64), but an isolated verifier/runtime
  environment and Linux provider mirror have not been configured or verified.

Before declaring a scored benchmark: review execution-role and secret consumption
coverage, verify parameter propagation in a modular
control and negative infrastructure variants, enforce the external isolation boundary,
verify the model runtime and norm-tool preflight, and freeze the final fixture manifest.
The present calibration control is intentionally not sufficient to establish all of these.
