# Evaluations

Evaluations are the acceptance boundary for changes to compaction, context assembly, routing, tools, and checkpoints.

## Case shape

Each versioned case identifies:

- a stable ID and task prompt;
- fixture/setup requirements;
- expected observable outcomes;
- allowed and forbidden side effects;
- metrics to capture.

`cases/smoke.json` is a schema seed, not yet an executable benchmark.

The [OpenTofu S3 development fixture](cases/iac-s3/README.md) has independently executed
mock-provider controls and an explicit three-arm workspace preparation/grading CLI.
The comparative model arms and constraint ablations are specified in
`docs/design/iac-delegation-eval.md`; they have not yet been executed.

The [production IaC pilot](cases/iac-production/README.md) extends this to a full
private ECS/RDS/S3 application foundation, with a shared prompt, fixed inputs,
coordinator-backed sequential/parallel schedules and independent mock graph grading.
The calibration controls ran locally; hosted model scores remain pending.

## Result shape

Generated results belong under `.harness/runs/` and are ignored by Git. A promoted summary may be committed when it records the harness version, runtime/model identity, configuration hash, task results, token metrics, latency, tool trace summary, and known limitations.
