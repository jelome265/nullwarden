# Stage 09 — Deliver

**One job:** create a factual handoff for review and controlled integration.

## Inputs

- Working: brief, plan, implementation, audit, remediation and verification reports.
- Reference: CONTRIBUTING.md and references/delivery-template.md.

## Process

1. Confirm audit and verification refer to the same final candidate revision.
2. Confirm every required finding has an explicit disposition.
3. Inspect the final diff and changed-file inventory.
4. Check for real secrets, plaintext vaults, generated artifacts and unrelated changes.
5. Summarize behavior, architecture impact, tests, scanners and limitations.
6. Record commit and branch update accurately.
7. Follow the current task's explicit Git authorization. Do not infer permanent direct-push permission from a prior task.
8. Do not merge, tag, publish or claim human approval without explicit authorization and actual action.
9. Write delivery handoff.

## Human check

The repository owner reviews the delivery summary and any consequential design, security or release decision. Completion of this stage is not automatically a release approval.

## Output

`stages/09-deliver/output/[run-slug]-delivery.md`.
