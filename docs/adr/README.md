# Architecture decision records

ADRs record consequential decisions and rationale. Status is explicit: proposed, accepted, rejected, superseded or deprecated. A proposed ADR is not binding approval.

| ADR | Subject | Status |
|---|---|---|
| ADR-0001 | Local-only v1 | Accepted from explicit repository-owner instruction |
| ADR-0002 | Core and CLI boundaries | Accepted from explicit repository-owner instruction |
| ADR-0003 | Argon2id and XChaCha20-Poly1305 direction | Accepted by repository owner on 2026-12-23; see [approval amendment](ADR-0003-approval-amendment-2026-12-23.md); Phase 02 research, benchmark and implementation validation remain required |
| ADR-0004 | Single encrypted snapshot persistence | Accepted by repository owner on 2026-12-23; Phase 03 implementation review and verification remain required |

## Approval record

On 2026-12-23, the repository owner explicitly approved ADR-0001 through ADR-0004. This records approval of the decisions as written in those ADRs; it does not approve unrecorded feature proposals, select exact dependency versions, freeze the candidate vault format, waive phase gates, or claim implementation or verification.

## Rules

- Record one decision per ADR.
- Include context, alternatives, consequences and revisit triggers.
- Record explicit human approval and its date; never infer approval from an agent-authored commit.
- Update the canonical contract and compatibility analysis alongside an accepted ADR.
- Keep superseded records for traceability and identify their replacement.
- An ADR cannot override product requirements, a higher-priority security requirement or a primary specification.
