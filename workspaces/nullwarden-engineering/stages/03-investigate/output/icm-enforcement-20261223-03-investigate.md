# ICM enforcement implementation — investigation report

Run ID: icm-enforcement-20261223
Inspected baseline revision: 720c2cea5da3967b670423667d143df29b6d4fcd (main); feature branch existed for the proposed change. Remote GitHub APIs and current files were inspected; local clone/network access was unavailable.

## Current-state evidence

| Requirement | Implementation path | Test/evidence | Evidence quality | Gap |
|---|---|---|---|---|
| Agent routing | AGENTS.md, CLAUDE.md, workspace routers | Root and workspace require nine stages | Normative text | No transition enforcement |
| Nine stage definitions | Stage contexts/templates | All nine stages and output routes exist | Normative text | No persisted run state |
| Docs integrity | Checker and docs workflow | Five unit tests and successful run | Mechanical check | Does not validate stage artifacts or semantic claims |
| Independent audit | Stage 06 context/template | Self-review explicitly non-independent | Normative text | No verified independent reviewer |
| Revision binding | Stage templates mention revisions | Report templates exist | Documentation only | No cross-stage exact SHA check |
| Rust CI | Phase 01 plan | fmt/check/test/Clippy and supply-chain checks planned | Planned | No Cargo workspace/product CI |
| GitHub integration controls | Repo metadata/API | Rulesets query empty; classic protection GET 403 | Partial external evidence | Branch protection state cannot be verified |

## Data flow and trust boundaries

A run manifest is committed with stage outputs. Each event records stage, actor declaration, output path, SHA-256, completion time and identities/digests of all preceding handoffs. Stage 05 establishes the implementation candidate. Stages 06/08/09 bind to it. Code-changing Stage 07 advances candidate and invalidates the prior audit. PR review evidence is retrieved from GitHub and must match the Stage 06 reviewer and exact current PR head.

## Failure, concurrency and resource analysis

- Reject malformed/duplicate-key JSON, path traversal, symlink escape, missing reports and changed bytes.
- Reject invalid stage order, incomplete handoffs and incorrect commit ancestry.
- No-code-change remediation preserves candidate; code-changing remediation returns to audit.
- Failed verification routes back to remediation.
- Changes outside the current run's referenced evidence after candidate make it stale.
- GitHub API errors, stale approvals, unresolved change requests, missing token or reviewer mismatch fail closed.
- Direct pushes to unprotected main bypass PR workflows; branch protection is mandatory.

## Security trace

| NW-SEC ID | Applicability | Current path | Negative test | Gap before change |
|---|---|---|---|---|
| NW-SEC-009 | CI/workflow and source-integrity trust | GitHub Actions, pinned actions and token permissions | Workflow/reviewer-policy tests | No ICM integration gate |

## Facts, inference, assumptions and recommendations

Fact: current CI checks structure and local links only. Fact: no product Rust workspace exists. Fact: prior Stage 06 evidence states its reviewer was the author. Inference: agents could skip stages because there was no automated transition check. Recommendation: preserve nine stages; introduce a stdlib manifest validator and PR gate.

## Contradictions and unresolved decisions

Owner must enable main branch protection and make a separate write-authorized human reviewer available. Current task authorizes implementation but does not provide a separate Stage 06 auditor.

## Conclusion

The gap is enforcement, not process design. A local state machine and GitHub integration checks address automation. Server-side branch protection and actual independent review remain external prerequisites.
