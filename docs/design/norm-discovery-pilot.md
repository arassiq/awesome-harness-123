# Task descriptions as norm discovery queries

Experimental CLI, not a policy change. On the 87-card corpus, literal catalog lookup checks
every supplied term against metadata; that is useful for short keywords but ordinary sentences
frequently match nothing. Optional `harness norms catalog . --intent "…"` uses local BM25 over
the IDs, titles, areas and Markdown sections of visible cards, returning at most five metadata
previews. Stable ID breaks ties. No extra provider call, dependency, disk index, full-body output
or automatic policy injection. Pagination reuses the prior page's last ID with the same query,
corpus and visibility. Drafts are excluded unless enabled, as for literal lookup.

Update: ranked lexical discovery is now the default `--query`; `--intent` is an alias.
The historical literal comparison remains reproducible via `--all-terms`.
Native OpenCode tools expose ranked discovery and exact-ID read without a JSON-action simulator.

## Pilot

Follow-up: [hosted GLM discovery smoke test](../research/glm-norm-discovery-trial.md).

Run `uv run python scripts/norm_discovery_eval.py`. A disposable initialized repo receives the
current library. All three arms use that repo and the public CLI. Ten positive descriptions have
one designated target each. Four out-of-domain descriptions test unwanted suggestions. The
manual-keyword arm is an informed human reformulation, not an observed GLM action. The fixture
is a development probe written with knowledge of the corpus, not a held-out benchmark.

| First-page result | Literal sentence | Manual keywords | Ranked sentence |
| --- | ---: | ---: | ---: |
| Target first (10) | 0 | 7 | 7 |
| Target in first five (10) | 0 | 8 | 10 |
| Empty on negative (4) | 4 | 4 | 2 |
| Mean stdout bytes across all 14 | 34 | 118 | 660 |

Decision: keep ranking optional. It found targets that the short keywords missed but did not
improve first choice, and weak overlap produced false positives. Do not interpret a nonempty
page as confidence. These are retrieval and response-size measurements, not token prices, latency
or implementation accuracy. Ranking tokenizes visible cards per invocation; no speedup is claimed.

Next experiment: freeze independently written tasks (including in-domain but absent norms),
compare a real worker with keyword/neighbor lookup vs the same worker also offered intent lookup.
Record actual tool reads, selected IDs, excess context and verified outcome per accepted task.
Only consider learned thresholds, persistent indexing or semantic retrieval after observing a
specific failure or measured latency problem.
