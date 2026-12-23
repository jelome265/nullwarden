# ICM enforcement implementation — research memo

Run ID: icm-enforcement-20261223
Candidate: feature branch based on 720c2cea5da3967b670423667d143df29b6d4fcd; Stage 05 will record the exact implementation commit.
Retrieval date: 2026-12-23.

## Evidence

| Question/claim | Source/authority | Version/date | Retrieved | Finding | Limitation |
|---|---|---|---|---|---|
| Can GitHub require PR reviews and status checks? | [Protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) | Current docs | 2026-12-23 | Branch protection/rulesets can require PRs, review and status checks. | Owner must enable rules; a workflow cannot stop a direct push by itself. |
| Can stale approvals be invalidated? | [Branch protection configuration](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/managing-a-branch-protection-rule) | Current docs | 2026-12-23 | Dismiss stale reviews and require approval of latest reviewable push. | Requires repository configuration. |
| Which review events can retrigger validation? | [Workflow events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) | Current docs | 2026-12-23 | pull_request_review supports submitted, edited and dismissed. | Each run must re-check the current PR head. |
| How can reviewer permissions be checked? | [Collaborators REST API](https://docs.github.com/en/rest/collaborators/collaborators?apiVersion=2022-11-28) | API 2022-11-28 | 2026-12-23 | GET /repos/{owner}/{repo}/collaborators/{username}/permission returns base role; fine-grained token docs require Metadata read. | API errors must fail closed. |
| How are workflow permissions scoped? | [Workflow permissions](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) | Current docs | 2026-12-23 | Explicit permissions scope GITHUB_TOKEN; unspecified permissions become none. | This PR workflow only needs contents and pull-request read. |

## Decision analysis

- Options: manual checklist; local CLI only; CLI plus PR checks and server-side branch protection.
- Criteria: reject invalid transitions, preserve provenance, least privilege, minimal dependencies, no new service.
- Findings: existing checker validates required paths and local Markdown destinations only. Stage contexts are normative text; existing Actions do not validate stage history. Rulesets API returned an empty list. Classic branch-protection read returned 403, so that state is unverified rather than assumed disabled.
- Recommendation: stdlib CLI/state manifest plus PR workflow. Bind Stage 06 to a distinct human reviewer who approves exact current PR head; require server-side protection for main.
- Trade-offs: hashes prove report integrity, not truth; human review remains necessary. Fail closed on missing APIs/evidence.
- Decision owner: repository owner for branch rules and residual-risk decisions.
- Status: implementation authorized by current task; branch protection remains an owner action.

## Conflicts and negative findings

No existing run validator or PR review gate. No Cargo.toml, apps/ or crates/ product implementation, so Rust CI is conditional. Rulesets query empty; classic protection status unreadable through this integration.

## Research disposition

- External research required: yes; official GitHub documentation checked.
- Scope changed: no.
- Stage 01 revision required: no.
- Unresolved: owner must enable required branch rules; independent Stage 06 reviewer must be available.
