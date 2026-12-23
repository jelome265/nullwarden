# Stage 01 — Select

**One job:** turn the user request into a bounded, traceable engineering run.

## Inputs

| Kind | Source | Scope | Purpose |
|---|---|---|---|
| Working | User request | Full request | Desired outcome and explicit constraints |
| Reference | Root authority | CLAUDE.md | Non-negotiable repository rules |
| Reference | Governance router | ../shared/governance-context/CONTEXT.md | Authority and human decisions |
| Reference | Product router | ../shared/product-context/CONTEXT.md | Product boundary |
| Reference | Select template | references/run-brief-template.md | Output shape |

## Process

1. Classify the work: product/documentation, feature, bug, security, dependency, migration, refactor, review or release.
2. Identify primary deliverable and affected bounded areas.
3. Separate user-specified requirements, accepted decisions, assumptions, recommendations, exclusions and open decisions.
4. Identify the target v1 phase and its prerequisites.
5. Decide security relevance. Mark yes for cryptography, secrets, passphrases, file parsing/persistence, process execution, CLI disclosure, dependency/build/release trust, or uncertain trust boundaries.
6. If relevant, select NW-SEC IDs and record why each applies. Do not invent new IDs here.
7. Define observable success conditions and evidence required.
8. Name files or surfaces likely to change, but do not prescribe implementation before investigation.
9. Record external research questions for Stage 02.
10. Write the run brief.

## Human check

Confirm the requested outcome and product boundary. When material product or cryptographic choices are only proposals, record the exact human decision required. An explicit user request to implement a documented scope may authorize execution without another planning loop; it does not authorize silently deciding unresolved high-impact trade-offs.

## Output

`stages/01-select/output/[run-slug]-brief.md` using references/run-brief-template.md.

## Stop conditions

Do not proceed when the request's primary outcome cannot be identified, an essential product decision is ambiguous, or required access/authorization is absent. State the single unresolved item rather than guessing.
