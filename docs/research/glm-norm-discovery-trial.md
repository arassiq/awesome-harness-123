# GLM discovery trial: does the worker need the catalog?

2026-12-08, OpenCode 2.2.1, OpenCode Go GLM-5.3-Flash (provider-default effort).
Actual hosted calls; single task, fixed order, no replication. Not a savings benchmark.

## Protocol

The assignment supplies the contract for a tenant-filtered activity feed, not a norm ID or
solution. Return a parameterized SELECT for the first/next page. A separate read-only SQLite
verifier checks first-page size, a timestamp tie, exhaustion and isolation of the second team.
The verifier accepted a correct control and rejected an incomplete SELECT before the trial.
This checks SQL on a SQLite fixture, not an actual PostgreSQL service, API or deployment.
The diagnostic target is `data.postgres-page`; a target read is not proof of compliance.

Each arm uses a fresh initialized disposable repo containing the same draft-inclusive corpus
(SHA-256 over sorted card bytes: `f2938f990a469018d8a1b4c1c6f5ba3756226a3ac1c724faa6e4ee099fbcd020`).
Both may query keywords, preview neighbors, and read an exact ID. The ranked arm may *also*
request intent search. Native worker tools are denied: the model requests one JSON action and
the driver executes the real catalog command or returns the selected card body. Each action
round uses a fresh OpenCode run with prior actions/observations replayed. This is not a test
of native OpenCode tool invocation, coordinator dispatch, or provider cache continuity.

## Optional discovery

Private artifacts: `.harness/runs/glm-norm-20261208T173652Z/{keywords,ranked}.json`.

| Tools offered | Actions actually requested | Catalog bytes | Independent SQL checks | OpenCode wall time |
| --- | --- | ---: | --- | ---: |
| Keywords + neighbors | final | 0 | pass | 10.79 s |
| Same + intent | final | 0 | pass | 19.00 s |

Both produced a correct query directly. The latency difference cannot be attributed to ranking:
no catalog command ran. No step-level token totals were captured; tokens, cache hits and billed
cost are unknown, not zero. No evidence of implementation lift on this task.

## Reproduce

The separate **explicit search/read** diagnostic used the same task, policy and model, but
required consulting a relevant card first. Private artifacts:
`.harness/runs/glm-norm-20261208T173749Z/{keywords,ranked}.json`.

| Tools offered | Observed result | Card opened | SQL verified |
| --- | --- | --- | --- |
| Keywords + neighbors | `keyset pagination activity feed` returned no candidates (34 bytes). Next response failed action JSON parsing. Two calls, 18.20 s. | None | No submission |
| Same + intent | Native tool-use event detected on the first call (exit 0, provider steps present, no error event); driver rejects native tool use in this mediated benchmark. 14.03 s. | None | No submission |

Do not count these as wrong SQL answers. The ranked request did not reach the BM25 catalog.
The native tool name and malformed response were not captured. Only the ranked diagnostic
emitted step-level token counters; unmatched instrumentation precludes comparing costs.
The runner now records bounded event-type lists and action text length for future diagnosis.
Neither condition demonstrates an advantage for either retriever. Before spending more quota,
test the action interface with synthetic event envelopes or bind discovery as real worker tools,
then use a held-out task whose project-specific requirements cannot be inferred from SQL alone.

### Commands

Native follow-up, 2026-12-08: `uv run python scripts/native_norm_smoke.py` tests the actual
managed OpenCode tools against a newly generated receipt known only to an on-demand fixture
card. First run (`native-norms-20261208T180413Z`) failed: inherited PWD selected the parent
checkout and GLM tried nonexistent skills. After matching PWD to subprocess cwd
(`native-norms-20261208T180450Z`), the runtime loaded the fixture plugin. GLM called
`norms_search("release receipt convention acknowledgement")`, then `norms_read` with the
correct ID and returned the exact receipt. Both native events reported completed. This is
registration, invocation and readback evidence, not a paired accuracy or cost comparison.

Coordinator follow-up: run artifacts under `.harness/runs/coordinator-norm-20261211T005751Z/`.
The actual dispatch provisioned a disposable Git worktree from tracked harness setup. Its
OpenCode `execute` events contain completed calls to both native norm tools. Search returned
the fixture ID; read returned the randomly generated receipt; the accepted worker report
contained that receipt, which was absent from the assignment. The original smoke summary
missed both calls because it expected direct tool names; the script now recognizes wrapped
calls with matching output evidence. No rule bodies were injected. This confirms tracked
setup, not automatic bootstrap of clone-local setup, filesystem isolation, or patch quality.

With a configured OpenCode account, run `uv run python scripts/glm_norm_trial.py` (may use
subscription quota). Use `--require-read` for the separate assisted-discovery diagnostic. Each
invocation creates new private JSON artifacts; do not commit raw runtime diagnostics.
