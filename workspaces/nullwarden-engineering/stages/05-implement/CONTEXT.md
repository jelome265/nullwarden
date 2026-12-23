# Stage 05 — Implement

**One job:** implement the approved plan without scope drift.

## Inputs

- Working: approved run brief, plan and investigation.
- Reference: applicable phase plan and canonical contracts.
- Reference: security skill and control router when relevant.
- Reference: references/implementation-report-template.md.

## Process

1. Confirm the plan and required human decisions are resolved.
2. Inspect the exact write set and current revision again.
3. Implement the smallest coherent vertical slice.
4. Keep Core free of CLI/process responsibilities.
5. Keep secret values out of logs, errors, Debug, argv and normal output.
6. Validate all untrusted input and metadata before KDF or resource-heavy work.
7. Preserve last-known-good vault data on failure.
8. Add tests for normal behavior, negative cases and failure modes.
9. Update canonical docs/ADR only when the implemented behavior or accepted decision changes.
10. Run targeted formatting, lint, unit and integration checks.
11. Inspect the diff for plan adherence, generated files and accidental disclosures.
12. Record exactly what ran and what did not.
13. Write an implementation report and route to Stage 06.

## Human check

Review changed design surfaces and the diff. If implementation deviates from the plan, explain the reason and revise the plan before audit.

## Output

`stages/05-implement/output/[run-slug]-implementation.md`.

## Rule

A green compile or test suite does not waive Stage 06 semantic audit.
