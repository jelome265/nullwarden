# ICM enforcement implementation — implementation plan

Run ID: icm-enforcement-20261223
Starting revision: 720c2cea5da3967b670423667d143df29b6d4fcd.
Authorized scope: implement the requested enforcement without changing the nine-stage ICM or adding an orchestration service.

## Requirements and exclusions

| Requirement | Source | Acceptance condition | Disposition |
|---|---|---|---|
| Reject invalid transitions/incomplete handoffs | User task | CLI and CI replay history and reject missing evidence | In scope |
| Bind implementation/audit/remediation/verification to exact SHAs | User task | Commit ancestry and candidate drift checks | In scope |
| Require independent human review | User task | Stage 06 auditor approves exact PR head; not contributor; write-authorized human | In scope |
| Run relevant CI | User task | Rust fmt/check/test/Clippy on Rust changes; pinned toolchain required | In scope |
| Server-side branch protection | Integration prerequisite | main requires PR, checks and independent approval | Owner action; write API unavailable |
| New framework/service/new ICM stages | Not required | None | Excluded |

## Design and ownership

| Component/path | Responsibility | Change | Dependency |
|---|---|---|---|
| scripts/ci/icm_run.py | State transitions, report validation, digests and commit binding | New CLI | Python stdlib + Git |
| scripts/ci/check_pr_review.py | GitHub review and contributor validation | New fail-closed API validator | Python stdlib + read-only GITHUB_TOKEN |
| scripts/ci/tests/ | State, evidence, remediation-loop and review-policy tests | New unit tests | unittest |
| .github/workflows/icm-integration.yml | Required PR checks | New workflow | GitHub Actions |
| workspaces/nullwarden-engineering/ENFORCEMENT.md | Normative usage/configuration | New documentation | Existing ICM |
| Routers/docs/checker | Make CLI mandatory and require its files | Focused edits | Existing source authority |

## Invariants and state transitions

- Only the next stage may complete.
- Every event includes its report digest and complete preceding handoff identities.
- Report paths must remain under the expected stage output directory.
- Stage 05 candidate descends from run base and contains a non-evidence change.
- Stage 06 audits current candidate; reviewer differs from every implementation author.
- Stage 07 code change advances candidate and returns to Stage 06; no code change preserves candidate and proceeds to Stage 08.
- Stage 08 pass advances to Stage 09; fail returns to Stage 07.
- Stage 09 requires passing verification of the latest audited candidate.
- Integration requires all stages and no unapproved changes after candidate.
- GitHub approval must match Stage 06 auditor and exact PR head; auditor must be a human, not a contributor, with write/maintain/admin permission.

## Security mapping

| NW-SEC ID | Threat/requirement | Code change | Positive test | Negative test | Gate |
|---|---|---|---|---|---|
| NW-SEC-009 | CI/source integrity | Least-privilege workflows, pinned checkout, manifest/review validators | Valid run/review | Missing evidence, bot/self/stale review, drift/API error | Required status checks + protected branch |

## Data compatibility, migration and rollback

No Nullwarden vault format or runtime data is changed. Manifest schema starts at version 1. Future changes require explicit schema-version handling. Failed validation does not advance state.

## Failure/concurrency/resource bounds

Bound event count, path resolution, API timeouts and pagination. Write manifest atomically. Cancel obsolete PR-head runs. CI jobs have read-only permissions.

## Exact ordered implementation steps

1. Implement stdlib run-state CLI and exact-candidate/evidence validation.
2. Implement GitHub reviewer-policy validation.
3. Add transition, handoff, hash, re-audit, drift, bot and stale-review tests.
4. Add PR workflow with stable check names and minimal permissions.
5. Extend documentation checker required paths.
6. Update agent/workspace/contributor routing and enforcement docs.
7. Run compile, unit, docs-integrity checks and record Actions evidence.
8. Open draft PR; keep blocked pending separate Stage 06 review, exact-head approval and branch rules.

## Tests and commands

- python3 -m py_compile scripts/ci/icm_run.py scripts/ci/check_pr_review.py scripts/ci/tests/*.py
- python3 -m unittest discover -s scripts/ci/tests -v
- python3 scripts/ci/check-icm-workspace --inventory
- GitHub Actions: ICM / State and evidence, ICM / Independent human review, ICM / Relevant implementation CI.

## Risks/open decisions

CI checks consistency, not honesty or audit quality. Human review remains required. Available GitHub integration cannot write branch rules, so owner configuration remains outstanding. Do not claim hard integration enforcement while direct pushes remain possible.

## Definition of done

Validator/tests exist; invalid transitions, handoffs and revision drift are rejected; PR workflow validates exact heads; agent docs require the CLI; PR opened as draft. Integration remains blocked pending separate Stage 06 review, approval and main branch protection.
