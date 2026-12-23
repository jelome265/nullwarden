# Architecture decision records

ADRs record consequential decisions and rationale. Status is explicit: proposed, accepted, rejected, superseded or deprecated. A proposed ADR is not binding approval.

| ADR | Subject | Status |
|---|---|---|
| ADR-0001 | Local-only v1 | Accepted from explicit repository-owner instruction |
| ADR-0002 | Core and CLI boundaries | Accepted from explicit repository-owner instruction |
| ADR-0003 | Argon2id and XChaCha20-Poly1305 direction | Proposed; Phase 02 research, benchmark and owner approval required |
| ADR-0004 | Single encrypted snapshot persistence | Proposed; Phase 03 review and owner approval required |

## Rules

- Record one decision per ADR.
- Include context, alternatives, consequences and revisit triggers.
- Never mark a decision accepted from an agent-authored commit or inferred preference.
- Update the canonical contract and compatibility analysis alongside an accepted ADR.
- Keep superseded records for traceability and identify their replacement.
- An ADR cannot override product requirements, a higher-priority security requirement or a primary specification.
