# Stage 08 — Verify

**One job:** produce reproducible proof against the exact candidate revision.

## Inputs

- Working: latest audit, remediation disposition and implementation report.
- Reference: active phase exit criteria and docs/engineering/testing-strategy.md.
- Conditional: NW-SEC control register and security context.
- Reference: references/verification-template.md.

## Process

1. Record the exact commit SHA and environment/toolchain.
2. Confirm no implementation-changing remediation remains unaudited.
3. Select required tests/scans from plan, audit and phase contract.
4. Run canonical repository verification script when present; until it exists, run and enumerate equivalent explicit commands.
5. Run focused real-boundary tests, full workspace tests, cross-platform jobs and resource/fuzz tests when required.
6. Run applicable dependency, license/source, secret and SAST checks.
7. Record scanner version/configuration/workflow, output and actual result. A failure or skipped scanner is not pass.
8. Map each NW-SEC ID to test/gate, revision, result and limitation.
9. Confirm failures, skips, flaky tests and environmental blockers are not hidden.
10. Confirm audit findings and residual risks are correctly dispositioned.
11. Write verification report.

## Human check

Review verification claims and any residual risk. CI output must be tied to the candidate SHA; do not copy a green result from a different commit.

## Output

`stages/08-verify/output/[run-slug]-verification.md`.

## Routing

A failed gate returns to Stage 07. If fixes change implementation, Stage 06 audit is mandatory before re-verification. A clean evidence package proceeds to Stage 09.
