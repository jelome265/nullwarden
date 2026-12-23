# ICM enforcement implementation — run brief

Run ID: icm-enforcement-20261223
Starting branch: engineering/enforced-icm-state-machine; base revision: 720c2cea5da3967b670423667d143df29b6d4fcd.
Classification: engineering governance, CI and repository tooling. Primary outcome: turn the documented nine-stage ICM into a validated, revision-bound state machine with PR integration gates. Target: Phase 00 governance/infrastructure; no Nullwarden runtime feature is introduced.

## Requirement provenance

| Requirement | Category | Source | Human decision needed |
|---|---|---|---|
| Preserve the existing nine stages | User-specified | Current repository/task | No |
| Reject invalid transitions and incomplete handoffs | User-specified | Current task | No |
| Bind implementation, audit, remediation and verification to exact commits | User-specified | Current task | No |
| Require relevant CI and independent human approval before integration | User-specified | Current task | No |
| Avoid an orchestration service or unnecessary framework | Engineering constraint | Existing project scope | No |
| Configure main branch protection | Integration prerequisite | GitHub protected-branch model | Repository owner must enable it |

## Scope

### In scope

- Python standard-library CLI for init, complete and validate.
- Run manifest containing ordered stage events, artifact digests, preceding-stage handoffs and candidate SHAs.
- Explicit remediation and verification loops; code-changing remediation requires re-audit.
- GitHub PR checks for state/evidence, independent human review and relevant Rust CI.
- Regression tests, enforcement documentation and agent/contributor routing updates.

### Explicit exclusions

No new ICM stages, external state service, database, product Rust implementation, automatic merge, or automated acceptance of security risk. A workflow file does not itself enable branch protection.

### Assumptions

The repository remains public and main is the integration branch. Existing Python documentation integrity tooling remains in place.

### Open decisions

The repository owner must enable the required main branch ruleset/protection. A separate human reviewer must complete Stage 06 and approve the exact PR head before this change integrates.

## Security applicability

- security_relevant: yes
- Rationale: This changes CI trust, evidence provenance, audit independence, workflow permissions and integration controls.
- Applicable control: NW-SEC-009 (CI and supply-chain/source integrity).
- Assets/boundaries: source integrity, audit evidence, reviewer identity, repository integration and workflow tokens.

## Success conditions

| ID | Observable outcome | Required evidence |
|---|---|---|
| ICM-ENF-001 | A stage cannot be skipped | Rejected transition test |
| ICM-ENF-002 | Missing or modified reports fail | Missing-artifact and SHA-256 tamper tests |
| ICM-ENF-003 | Audit and verification use current candidate | Exact-SHA positive/negative tests |
| ICM-ENF-004 | Code-changing remediation returns to audit | State-machine regression test |
| ICM-ENF-005 | PR requires independent human approval of exact head | Review policy tests and workflow check |
| ICM-ENF-006 | Relevant CI runs when Rust source is changed | Workflow path detection and pinned-toolchain requirement |
| ICM-ENF-007 | Documentation integrity remains active | Existing checker/workflow evidence |

## Research questions

Verify GitHub review, collaborator permission, workflow-token and branch-protection semantics; define the smallest manifest/evidence contract; confirm the correct PR and review event triggers; inspect existing repository rules.
