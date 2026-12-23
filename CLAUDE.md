# Nullwarden repository authority and agent router

This file is the root entry point for repository work. Read it before changing files, running a phase, or writing implementation.

## Required routing order

1. Read this file.
2. Read workspaces/CLAUDE.md and select the primary work domain.
3. Read only the selected workspace's CLAUDE.md and CONTEXT.md.
4. Enter the active ICM stage at its CONTEXT.md.
5. Load only the authoritative documents and skills declared by that stage.
6. Inspect the current source revision and working artifacts before changing anything.

Do not bypass the workspace router because a task mentions code, Rust, security, documentation, CI, cryptography, or GitHub.

## Authority

- docs/README.md defines canonical product, architecture, security, engineering, and decision sources.
- docs/product/v1-scope.md records the user-decided boundary and proposed capability set; docs/product/open-decisions.md distinguishes confirmed requirements from proposals.
- docs/security/security-control-register.md owns security-control IDs.
- docs/adr/ contains accepted architecture decisions.
- workspaces/ and map/ are routing and workflow infrastructure, not independent product authority.
- v1/ contains target implementation plans. A phase document is not evidence that its work has been implemented.
- stage output files are working artifacts. They become evidence only to the extent their contents and source references establish it.

When sources conflict, apply docs/README.md's hierarchy and record the conflict. Never invent a decision or weaken a security contract to match incomplete code.

## Product invariants

- V1 contains exactly two deliverables: Nullwarden Core and Nullwarden CLI.
- V1 is local-only. No Nullwarden server, cloud control plane, remote API, synchronization, account system, or telemetry upload.
- Rust is the implementation language.
- Core owns domain invariants, cryptography, vault format, and local persistence.
- CLI owns interaction and output policy. Child-process invocation is conditional on explicit acceptance of NW-DEC-003.
- Secret values must remain inside an authenticated encrypted payload. Profile names must also remain encrypted if the optional profile model is accepted.
- Secret values and passphrases never appear in ordinary output, logs, errors, or argv.
- Never implement custom cryptography.
- Never claim protection against a compromised endpoint.
- No implementation completion claim without source revision and relevant verification evidence.

## Mandatory ICM enforcement

Every bounded engineering run MUST use the executable ICM state machine described in [workspaces/nullwarden-engineering/ENFORCEMENT.md](workspaces/nullwarden-engineering/ENFORCEMENT.md).

- Initialize a unique run manifest with `scripts/ci/icm_run.py init` before Stage 01 work.
- Complete stages only through `scripts/ci/icm_run.py complete`; never hand-edit the manifest or skip a transition.
- Each stage report must be committed with its updated manifest. The validator checks the required artifact path, required headings, SHA-256 digest and complete preceding-stage handoffs.
- Stage 05 records the source candidate commit. Stage 06, Stage 08 and Stage 09 must bind to the exact candidate. Code-changing remediation invalidates the prior audit and requires a new Stage 06.
- A PR is not integration-ready until Stage 09 is complete, the trusted base-branch ICM checks pass, every stage has a trusted GitHub Actions attestation, and a genuinely independent human reviewer approves the exact PR head. Git author/committer metadata is attribution only, not authenticated actor identity.
- Never describe a local validation as integration approval. GitHub branch protection is part of the enforcement boundary; without required checks and review rules, direct pushes can bypass CI.

## Engineering operating rules

- Inspect before changing; search existing abstractions and tests.
- Prefer the smallest coherent change and avoid speculative crates or generic frameworks.
- Preserve existing valid vault data on any failed mutation or migration.
- Validate untrusted lengths and algorithm/profile metadata before expensive KDF or allocation.
- Security-sensitive tests use real cryptography, filesystem I/O, argument handling, and child processes. Do not replace the boundary under test with a fake and claim security proof.
- No production unwrap/expect/panic/todo/unimplemented/unreachable or unsafe Rust by default.
- No blanket lint suppression, disabled security checks, or scanner skips to obtain green CI.
- Never introduce real credentials into fixtures, documentation, commits, or test artifacts.
- Do not rewrite history or force-push. Direct pushes are allowed only when the current user request explicitly authorizes them.
- Do not merge or claim human approval without an actual human action.

## Current baseline

The repository is documentation-first. The README and canonical design documents describe target behavior. Executable Core/CLI implementation, product build/test CI enforcement, and release artifacts are not established. The repository currently has a documentation-only integrity workflow.

## Routing

| Work | Destination |
|---|---|
| New or continuing engineering run | workspaces/nullwarden-engineering/CONTEXT.md |
| Product/scope decision | docs/product/ then record accepted decision in ADR where consequential |
| Security control | docs/security/ and engineering ICM security route |
| Phase execution | v1/README.md then selected phase contract |
| Change impact | map/CLAUDE.md |
| Documentation authority | docs/README.md |
| Repository contribution rules | CONTRIBUTING.md |
