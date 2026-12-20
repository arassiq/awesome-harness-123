# Review this fixture before scoring

- [Worker task](task.md): the same product requirements for every arm.
- [Starting infrastructure](starter/): pinned OpenTofu/AWS provider and public interface,
  two empty candidate files. Only these two files are worker-owned.
- [Independent acceptance](acceptance.tofutest.hcl): mocked bucket configuration checks.
- [Known-good control](control/): grader calibration, **not** worker material.
- [Experiment design and ablations](../../../docs/design/iac-delegation-eval.md).

This is a **development fixture**, not a frozen gold benchmark. JSON syntax and fixed resource
addresses deliberately reduce the verifier's execution surface; that might also constrain a
model accustomed to HCL. Before using it for a general infrastructure performance claim,
compare a more open HCL fixture with equivalent semantic checks inside an appropriately isolated
runtime. The fixed public output contract is meaningful; incidental naming or syntax rules
should not masquerade as production requirements.

The verifier never loads candidate-owned tests, backend, provider configuration or additional
files. It starts with a trusted fixture, admits only the two checked JSON files, and uses a mock
AWS provider. The IAM policy is checked structurally because the mock cannot establish real
policy-generation or authorization semantics. No AWS deployment or IAM simulation is claimed.

```sh
uv run python scripts/iac_s3_eval.py prepare .harness/runs/iac-s3-review
# Edit candidate files in each arm (no automated model execution yet).
uv run python scripts/iac_s3_eval.py grade .harness/runs/iac-s3-review/frontier .harness/runs/iac-s3-review/frontier-grade
```

Grading requires OpenTofu 1.13.11 and AWS provider 5.100.0. Use a trusted local provider directory
via `--mirror` to avoid repeated network setup during measured arms. Setup can fetch provider
packages; the grader strips inherited environment credentials and does not run a real apply.
The test's `command = apply` applies only to mocked state.
