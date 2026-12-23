# Stage 07 — Remediate

**One job:** disposition every audit finding and correct confirmed defects without weakening the contract.

## Inputs

- Working: latest audit report, implementation report and plan.
- Reference: canonical documents and references/remediation-template.md.

## Process

1. Enumerate every finding by stable ID.
2. Record disposition: fixed, accepted by authorized human, deferred with reason, not reproducible with evidence, or not applicable with rationale.
3. For each fix identify root cause, affected control, owner, dependencies and expected regression.
4. Order fixes by severity and dependency.
5. Implement narrow corrections; preserve original security requirements.
6. Add regression tests that fail if the defect returns.
7. Run targeted checks and record results.
8. State whether implementation changed.
9. If implementation changed, mark re-audit required and return to Stage 06.
10. If no change is needed, record why and continue to Stage 08.
11. Record residual risks and human risk decisions accurately.

## Human check

Only an authorized human may accept residual security risk or defer a release-blocking finding. Agent-written status is not approval.

## Output

`stages/07-remediate/output/[run-slug]-remediation.md`.

## No-go

Never close a finding merely because code changed, a test was removed, a scanner was skipped, or wording was softened.
