# Stage 06 — Audit

**One job:** independently assess logical and security correctness against approved contracts.

## Inputs

- Working: brief, plan, research, investigation and implementation report.
- Conditional re-audit inputs: preceding Stage 06 audit, Stage 07 remediation report and regression evidence for every finding changed.
- Reference: engineering-review and applicable security/offensive skills.
- Reference: canonical product, architecture, file-format and control documents.
- Reference: references/audit-template.md.

## Process

1. Confirm exact candidate commit and complete changed-file set.
2. Reconstruct each requirement from authoritative documents, not implementation comments.
3. Inspect real call paths, ownership, state mutation, serialization, crypto, filesystem operations, process environment and errors.
4. Challenge assumptions, concurrency, malformed inputs, rollback, resource limits, and platform semantics.
5. Check tests execute the relevant security boundary and assert protected side effects.
6. Challenge each applicable NW-SEC control.
7. Record requirement → implementation → test/evidence → disposition.
8. Classify each row PASS, PARTIAL, FAIL or NOT APPLICABLE with rationale. Missing evidence is not PASS.
9. Classify finding severity and root cause; separate fact, inference and recommendation.
10. Write audit report and explicit next-stage handoff.

## Independence

A formal independent audit must be performed by a reviewer who did not author the implementation under review. A self-review or a second pass by the same agent may identify defects, but it must be labelled preliminary/non-independent and does not satisfy an independent-review exit criterion. Never claim independence based solely on a different tool or separate report file.

Do not audit only the implementation report. Reconstruct and inspect the code yourself. CI is supporting evidence, not semantic correctness proof.

## Human check

Review finding severity, evidence, and unresolved material risks. Do not suppress or downgrade findings to achieve a green status.

## Output

`stages/06-audit/output/[run-slug]-audit.md`.

## Routing

Always hand off to Stage 07 Remediate. If remediation changes source or tests, return to this stage for a new audit before verification.
