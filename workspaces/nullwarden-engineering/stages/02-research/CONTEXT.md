# Stage 02 — Research

**One job:** decide what external evidence is required and gather it when material.

## Inputs

- Working: Stage 01 run brief.
- Reference: shared/context-loading.md.
- Reference: shared/external-context/CONTEXT.md.
- Conditional: shared/security-context/CONTEXT.md when security_relevant=yes.
- Reference: references/research-template.md.

## Process

1. Read the run brief and list exact claims/decisions that need verification.
2. Decide whether repository evidence is sufficient for each claim.
3. For current/niche facts, search primary authoritative sources first.
4. Compare publication/update date with retrieval date and intended version.
5. Record specification/version, crate release, advisories, platform semantics and measured evidence as applicable.
6. Distinguish normative sources, guidance, research, vendor claims and inference.
7. State uncertainty, conflicting evidence and limitations.
8. Recommend options only where a decision is required; do not present recommendation as approved.
9. If evidence materially changes scope, return to Stage 01 and revise the brief.
10. Write a memo or explicit no-external-research decision.

## Human check

Review consequential trade-offs, especially cryptographic algorithms, KDF cost profile, file format, supported OS and data-loss behavior. A link list alone is not a research conclusion.

## Output

`stages/02-research/output/[run-slug]-research.md`.

## Stop conditions

Do not proceed with stale or unverified security claims, ambiguous algorithm support, or a dependency whose provenance/advisory state cannot be assessed.
