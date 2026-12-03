# Worker reports and scoped tool approval

Status: Parser hardening implemented; evidence and approval changes remain discussion drafts.
No permission settings changed.

## Two separate trust boundaries

Deterministic parsing means the same input follows the same rules. It does not make a worker's
claims true. Filesystem enforcement protects resources; report validation protects the interface
through which worker-controlled data reaches the coordinator and manager.

The current reader never executes report strings as commands. Verification commands come from
the manager-owned work order. Reports do not directly set task status or establish test success.

## Existing report guardrails

`validate_report` requires exactly `action`, `state`, `result`, `unresolved`, and `evidence`.
The first three must be nonempty strings; the last two must be string arrays. The normalized
serialized report has a provisional 4,096-byte limit. The file reader permits at most 16 KiB of
raw input, allowing formatting overhead. Invalid reports fail dispatch. Verification and explicit review
remain separate lifecycle operations, with source-identity checks before acceptance.

These guards are structural. Evidence entries remain free-text worker claims. An empty evidence
array is permitted, and acceptance does not currently require `unresolved` to be empty or explicitly
waived. A report's reassuring prose is not a deterministic success signal.

## Implemented reader hardening (2026-12-02)

`awesome_harness.reports.read_report` opens each path component through directory descriptors
without following symlinks, then opens the final entry with no-follow/nonblocking flags. It requires
a regular file and reads at most the 16 KiB bound plus one byte from that same open descriptor.
Unsupported no-follow/directory primitives fail closed. The reader rejects duplicate keys and
nonstandard JSON constants; invalid UTF-8, malformed JSON, and excessive parser nesting produce a
bounded failure. Existing schema validation also rejects strings that cannot encode as UTF-8.

Fourteen public-CLI scenarios cover valid reports, missing/malformed/oversized reports, duplicate
keys, nonstandard constants, nesting, invalid UTF-8, escaped surrogates, final/parent symlinks,
FIFOs, directories, and false success claims. The FIFO case completes without waiting for a writer.
False claims cannot substitute for independent verification or explicit acceptance.

This does not authenticate reports, prevent concurrent modification by an authorized writer,
reject every possible hard link, or contain a worker with unrestricted host access. Pinning
directory descriptors prevents symlink redirection during traversal, but is not a replacement for
protecting the store and its ancestors through filesystem authority controls.

## Hardening plan and remaining gaps

1. Read the report as untrusted filesystem input: open safely, require a regular file, reject
   symlink redirection, and read at most the configured byte bound plus one byte. The current
   previous `stat` then `read_text` sequence followed symlinks and had a size-check/read race.
   Implemented above; broader authority/regular-file mutation limits remain explicit.
2. Decode strict UTF-8 and JSON, rejecting duplicate keys and nonstandard constants. Convert
   malformed/deeply nested input into a bounded failure rather than a coordinator crash. Bound
   collection sizes and text where needed; document limits as interface limits, not tuned optima.
   Strict decoding is implemented; the existing total byte bound remains the collection/text bound.
3. Have the coordinator attach task, attempt, turn, and artifact association from its own launch
   record. A worker echoing the right IDs is not proof that its claims are authentic or correct.
4. Replace opaque evidence strings with typed, bounded references only after reviewing schema
   compatibility. Resolve eligible paths inside the permitted workspace/artifact namespace, reject
   escapes and symlinks, and record existence/content identity separately from the worker's claim.
   Never run a command, fetch an arbitrary URL, or ingest a whole referenced file automatically.
5. Define unresolved-work handling explicitly. Proposed behavior: hold acceptance for recorded
   blockers unless the manager explicitly resolves or waives them with a recorded reason. Do not
   silently introduce this as canonical policy before review.
6. Present report prose as quoted/untrusted worker content. A valid JSON string can still contain
   instructions aimed at the manager. Keep it distinct from coordinator-observed process, source,
   and verification facts; do not claim schema validation prevents prompt injection.

## Scoped auto-approval proposal

Interpret the user's idea as avoiding interactive approval for routine worker operations, not
as disabling coordinator or host protections. First investigate the installed runtime's actual
permission model and noninteractive behavior; different model behavior alone does not establish
which component is denying a tool call.

Collect sanitized evidence of the requested tool/action, responsible approval layer, decision,
and missing capability. Distinguish a model not requesting a tool, a runtime denying it, and an
outer execution environment rejecting access. The harness must not bypass that outer authority.

Once enforcement exists, a reviewed profile could preauthorize edits/scratch writes and selected
commands inside the permitted environment. A shell command is not safe merely because its cwd is
the worktree. Subprocesses, Git metadata, credential access, Docker control, and external services
must remain inside their independently enforced boundaries. Dependency installation and network
access require explicit scope. Profile changes do not silently expand a running worker's rights.

## Acceptance evidence before promotion

Use public-CLI fixtures for missing, malformed, oversized, duplicate-key and deeply nested reports;
symlink/nonregular input; stale reports; evidence path escapes; and unresolved-work handling after
its policy is accepted. Assert bounded errors, no acceptance, and no unintended reads/writes.
Verify that fake success claims cannot substitute for the assigned verification run.

For approval profiles, demonstrate permitted edits without interactive prompts and blocked outside
writes from child processes. Then run a real worker with explicitly approved authentication setup.
Keep broader access failures visible; never fall back to unrestricted execution silently.

Related: `filesystem-enforcement.md`, `../specs/coordination-v1.md`, and
`../research/session-continuation-trial.md`. Implemented parser checks are distinguished above from
remaining proposals. Neither establishes semantic truth, filesystem containment, or a research result.
