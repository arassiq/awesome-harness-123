# Did GLM apply the repository's stale-edit rule?

Development trial, 2026-12-09 Pacific. GLM-5.3-Flash via OpenCode Go, one live invocation per
arm, fresh disposable Git repos, fixed order A/B/C, provider-default effort. No retries.
Private artifacts: `.harness/runs/stale-note-20261210T072236Z/{manifest,A,B,C}.json`.
The manifest pins the pre-run task, fixture rule and runner/verifier by SHA-256.

**Assignment:** implement the SQL mutation and stale-response mapping for a notes endpoint with
an existing project convention. The worker sees the storage/adapter interface but not the
verifier. It returns SQL and response fields; this tests a slice of an endpoint, not file edits,
deployed HTTP or PostgreSQL concurrency. All arms use the same standard library plus one
synthetic project rule. A has no norm tools, B may search/read, C receives that rule directly.
Only B can look up the rule; this diagnoses access to local knowledge, not general coding ability.

| Arm | Observed actions | Independent result | CLI wall time |
| --- | --- | --- | ---: |
| A: no norm tools | No recorded calls | JSON decode error; no gradeable SQL outcome | 13.95 s |
| B: native retrieval | Two searches; opened generic conditional update, then project stale-edit rule | 6/6 passed | 10.26 s |
| C: exact rule supplied | No recorded calls | 6/6 passed | 7.54 s |

B searched `stale response optimistic concurrency conflict status notes service save`; the
project rule ranked first. Its next query ranked the generic rule first. The generic rule's
HTTP If-Match example uses 412; this API takes a revision in the payload and its client needs
409 and the exact reload/merge response. B returned the local convention. Its two previews
and two bodies totaled 2,620 output bytes, not 2,620 tokens. B had some usage events; A and C had
none recorded. No comparable total provider or manager cost. No latency ranking from one sample.

The grader executed candidate SQL on SQLite with restricted operations. Checked: first writer
gets the incremented revision, stale writer gets no row, winner's body and unrelated rows remain
unchanged, next valid edit succeeds, correct conflict status, correct conflict body. Before the
trial a positive control passed and negative controls (lost update, wrong envelope) failed.

**Interpretation:** B discovered and applied the same rule that C was handed. That is positive
evidence for the complete native retrieval-to-behavior path on one task. A cannot establish a
behavioral delta: its parse failure was not a wrong SQL result. The initial recorder did not
retain the malformed payload or parse stage. Future runs now log bounded diagnostic text and
stage; the original run was not rescored or silently replaced.

Reproduce controls offline with `uv run python scripts/stale_note_eval.py`. Adding `--live`
uses subscription quota. Before further hosted runs, verify failure classification with canned
responses, then counterbalance arms across held-out tasks. Keep artifact/format failures visible
alongside implementation failures and measure total cost only when usage coverage is comparable.

## Transfer follow-up

Replayed the original A response from the local session: one fenced JSON object followed by
prose. SQL and status passed; the project-specific body failed. The original ungraded log
remains unchanged. The updated parser accepts that unambiguous shape; ten parser tests passed.

Ran `uv run python scripts/norm_transfer_eval.py --live` with GLM-5.3-Flash.
Private logs and frozen manifests: `.harness/runs/norm-transfer-20261211T073325Z/`.

| Case | Order | A: no guidance | B: native retrieval | C: exact rule |
| --- | --- | --- | --- | --- |
| Webhook replay | BCA | 4/6; wrong status and body | 6/6; 2 searches and 2 reads, 2,649 output bytes | 6/6 |
| Lease renewal | CAB | 5/7; wrong status and body | 7/7; 1 search and 1 read, 1,100 output bytes | 7/7 |

Both A runs passed every database check. On webhook replay, the first search found generic
implementation guidance; the second ranked the project rule first. On renewal, the first
search ranked the project rule first. B read the exact project rule in both cases. A webhook
and B renewal each emitted an unsuccessful skill event; neither prevented grading.
Usage coverage was incomplete, particularly in C. One run per arm on synthetic SQLite
adapter tasks does not establish general reliability, latency or billed savings.
