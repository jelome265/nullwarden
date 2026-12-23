# Stage 04 — Plan

**One job:** convert approved scope and investigation evidence into an implementable, testable change contract.

## Inputs

- Working: run brief, research memo, investigation report.
- Reference: active phase PLAN.md.
- Reference: relevant canonical architecture/security/testing documents.
- Reference: references/implementation-plan-template.md.

## Process

1. Carry requirements, exclusions, assumptions and open decisions from Stage 01 without silently expanding scope.
2. Define exact modules/files and component ownership.
3. State invariants and state transitions affected.
4. Define data-format, compatibility, migration, filesystem and rollback impact where applicable.
5. Define secret flow, plaintext exposure and failure behavior.
6. Map each applicable NW-SEC ID to requirement/threat, implementation path, negative test and gate.
7. Specify tests at unit, integration, CLI, platform, fuzz and scanner levels as applicable.
8. Define commands and measurable acceptance evidence.
9. Order work by dependency and minimize unnecessary abstractions.
10. Record implementation risks, unresolved decisions and no-go conditions.
11. Audit the plan for scope creep and contradictions.
12. Write the implementation plan.

## Human check

The repository owner reviews material changes to scope, crypto, file format, portability or recovery semantics. No such decision may be represented as accepted without actual approval. A user may explicitly authorize execution for already-bounded work.

## Output

`stages/04-plan/output/[run-slug]-plan.md`.

## Stop conditions

Do not implement with unresolved high-impact crypto, persisted-format, data-loss, or security semantics. Resolve or explicitly defer them with a safe non-release boundary.
