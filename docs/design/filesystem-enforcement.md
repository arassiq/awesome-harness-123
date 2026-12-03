# Worker filesystem enforcement

Status: Discussion draft. No enforcement backend selected or installed; no permissions broadened.

## Problem and current behavior

An earlier live worker edited the manager checkout instead of its assigned worktree. Aligning
`cwd`, `PWD`, and the prompt corrected the next trial, but these are guidance and execution context,
not access controls. A worker running with the user's filesystem access can still target another
checkout by absolute path. Post-run scope checking detects some violations inside the assigned
checkout; it does not undo writes or inspect every external path.

The desired next property is narrower and testable: when an enforced profile is requested, the
worker and its subprocesses cannot write outside explicitly granted locations. Read restrictions
are a separate, important part of the profile, especially for private history and credentials.
This is not a claim of general protection against every malicious process or network service.

## Proposed responsibility split

The coordinator remains trusted. It creates source snapshots and workspaces, owns the task ledger,
launches the restricted worker, captures output, runs independent verification, and records review.
The worker receives bounded inputs and writes implementation files plus a worker-owned report.
It does not gain write access to the coordinator database or verification evidence.

The worker's report is still an untrusted claim even if access controls protect the ledger.
Worker stdout/stderr can be captured by coordinator-opened pipes or file descriptors without
granting the worker access to the entire artifact store.

The runtime adapter should take an explicit launch description: workspace, read/write grants,
runtime-state locations, and selected enforcement profile. Platform-specific enforcement belongs
behind this boundary, not inside work-order prose. Future UI callers use the same launch boundary.

## Proposed minimum grants

- Assigned workspace: writable implementation checkout. File-pattern scope remains a separate
  assignment rule; directory confinement does not enforce every acceptance-file restriction.
- Attempt/turn scratch and report directory: writable, separate from authoritative manifests.
- Dedicated runtime state/cache: writable only to the extent the selected runtime needs it.
- Required tools and dependencies: readable/executable; package installation needs an explicit
  destination inside granted storage, rather than implicitly writing global caches.
- Manager checkout, sibling workspaces, coordinator store, and verification results: not writable.
- Personal documents and unrelated runtime sessions: not readable by default in a restrictive
  profile; exact read requirements must be validated rather than granting the whole home directory.

Changing a process's `HOME` or environment alone is not enforcement. Authentication integration
must be designed and approved; do not copy credentials into a repo or grant all private OpenCode
state simply because startup otherwise fails. Existing nested-runtime approval limits remain.

## Git and service boundaries

Linked worktrees share Git metadata. Allowing unrestricted writes to their common Git directory
could affect sibling checkouts and refs; making it entirely read-only can break normal Git
operations. Initial restricted workers should not need commit/push or Git metadata mutations.
Read-only metadata may still expose repository history. If that boundary is unacceptable or tools
require metadata writes, evaluate an independent disposable repository or materialized source copy
with its own Git metadata. That changes provisioning and needs explicit review.

Filesystem controls alone are insufficient if the worker can ask an unrestricted service to act
for it. In particular, Docker socket access can defeat the intended boundary. Keep service setup
and Docker control with the coordinator/verifier, not the implementation worker. Arbitrary MCP,
shell helpers, or other local services also require an authority review.

## Backend alternatives, not a selection

### Agent-operated launch from Codex (discussion, 2026-12-03)

The immediate integration does not require the user to operate a terminal or a new daemon.
The agent invokes the project CLI using its explicit checkout interpreter and module:

```bash
/Users/aaronrassiq/Desktop/awesome-harness-123/.venv/bin/python -m awesome_harness.cli task --store /absolute/private/store dispatch TASK_ID --model PROVIDER/MODEL
```

Run from this checkout and verify the imported module path; the globally installed `harness`
entry point uses a separate uv tool environment and should not be assumed to contain uncommitted
checkout changes. An absolute executable path avoids PATH ambiguity but does not itself enforce
authority, provenance, or immutable code.

The agent's ordinary execution sandbox currently denies the listener needed by OpenCode's private
server. A separately approved invocation outside that sandbox is the immediate live-test route,
not a bypass hidden inside a tool wrapper. The approval must explicitly cover the child worker's
actions as well as the coordinator command. Earlier live continuation trials used approved
execution; the later sandbox-only denial probes did not have equivalent authority.

Use command-specific approval initially. A blanket reusable allow for `harness`, `python`, or `uv`
would authorize much more than reading task state: dispatch can launch arbitrary commands, and
verification executes project-controlled code. Repo-local mutable wrappers are not a trusted
security boundary. Reusable approval requires review of the exact operations and worker isolation;
no persistent grant or local Codex policy change is made by this discussion.

Official basis: [sandbox and approvals](https://learn.chatgpt.com/docs/sandboxing.md) and
[command rules](https://learn.chatgpt.com/docs/agent-configuration/rules.md). Rules can authorize
execution outside the sandbox but remain subject to higher-priority managed restrictions.

The scalable alternative is an explicitly authorized execution service with narrow validated
operations, access control, and a sandboxed worker launcher. A future UI and agent tool could share
that service, but MCP/HTTP transport alone grants no legitimate authority and solves no isolation
problem. This is a future architecture option, not permission to route around current denials.

### Worker containment backend

An OS-level process sandbox could retain host tools and paths, but backend support, descendant
coverage, path resolution, and actual runtime compatibility must be proven on the target machine.
A container/VM boundary offers a different isolation route, but entails explicit mounts, toolchain
setup, authentication, networking, and host-path mapping. A container alone is not a guarantee if
it receives broad mounts, privileges, or a Docker socket.

Do not pick a backend from familiarity alone. The next spike should test these alternatives against
the same small launch contract. No platform capability or runtime compatibility is assumed here.

## Proposed rollout and acceptance

1. Inventory actual worker reads/writes using a disposable fixture and sanitized observations.
   Establish required runtime storage, toolchain access, and credential mechanism without dumping
   private environment values or session files.
2. Select and review the minimum grants and one backend for this machine. Record what it cannot
   enforce, including reads, subprocesses, Git metadata, network/service authority, and permissions.
3. Add an opt-in enforced profile. If its backend or grants cannot be established, fail before
   worker execution; never silently fall back to unrestricted execution. Existing unconfined mode
   must be labeled honestly rather than renamed as secure.
4. Run deterministic public-CLI boundary tests: permitted workspace/report writes succeed;
   manager/sibling/ledger/evidence writes fail and leave sentinels unchanged. Include absolute paths,
   `..`, symlink escapes, and spawned child processes. Include reads when read isolation is claimed.
5. Verify startup and same-session follow-up with the real runtime after separate approval for
   any authentication or access changes. Run independent acceptance tests and review artifacts.
6. Record backend/profile version and effective non-secret grants with each attempt. Follow-ups
   retain the pinned profile; requested changes require reconciliation or a new attempt, not silent
   mid-run expansion. Compare correctness and operational overhead before making it the default.

Boundary tests are acceptance evidence, not proof of resistance to every hostile program. Independent
verification also executes project code and needs its own enforcement assessment; worker confinement
must not be advertised as end-to-end containment of the verifier or its service environments.

## Current open question

Should the first supported profile prioritize accidental cross-checkout write prevention while
preserving host tooling, or restrict reads and runtime state as well from the outset? The former
is a narrower useful milestone, but must never be presented as credential or privacy isolation.

## Evidence and related work

- `../research/session-continuation-trial.md`: observed wrong-checkout failure and corrected trial.
- `../research/isolation-audit.md`: existing worktree, verification, and permissions limitations.
- `../specs/coordination-v1.md`: current dispatch/session/verification contract.

This draft is engineering reasoning from the observed failure, not a new literature result.
