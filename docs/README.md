# Canonical documentation index

This directory is the authority for Nullwarden product, architecture, security, engineering, and governance decisions. It describes intended behavior; implementation status requires source code and revision-bound evidence.

## Source-of-truth hierarchy

1. Applicable law or binding security requirement, if relevant.
2. Current primary specification for a cryptographic primitive, protocol, operating-system API or dependency.
3. Approved product decisions and the user-confirmed v1 boundary.
4. Security architecture, cryptography/key-management and threat-model contracts.
5. System architecture, data model, file-format and CLI contracts.
6. Testing, dependency, release and operations contracts.
7. Accepted architecture decision records.
8. ICM routing/context documents.
9. Implementation convenience, comments and informal discussion.

A source governs only its own subject. External specifications do not decide product scope. An ADR cannot override security requirements. Code or tests cannot silently weaken a governing contract.

## Canonical documents

| Subject | Location | Authority |
|---|---|---|
| Product definition | product/product-definition.md | Product intent and hypotheses |
| Open decisions | product/open-decisions.md | Confirmed boundaries, proposals and human decisions |
| V1 scope | product/v1-scope.md | User-decided boundaries and proposed features |
| Glossary | product/glossary.md | Shared terminology |
| System architecture | architecture/system-architecture.md | Components and runtime boundaries |
| Data model | architecture/data-model.md | Vault/profile/secret invariants |
| Vault file format | architecture/vault-file-format.md | Persisted encrypted envelope |
| Threat model | security/threat-model.md | Assets, attackers and residual risk |
| Cryptography | security/cryptography-and-key-management.md | Proposed KDF, AEAD and key lifecycle |
| Security controls | security/security-control-register.md | NW-SEC-001 through NW-SEC-010 |
| CLI disclosure | security/cli-secret-exposure.md | Input/output/process environment |
| Testing strategy | engineering/testing-strategy.md | Evidence authenticity and test gates |
| Rust standard | engineering/rust-engineering-standard.md | Language and quality policy |
| Non-functional requirements | engineering/non-functional-requirements.md | Security, durability, performance and bounds |
| Errors/logging | engineering/error-and-logging.md | Failure and disclosure semantics |
| Supply chain | engineering/dependency-and-supply-chain.md | Dependencies, CI and artifacts |
| Documentation authority | governance/documentation-authority.md | Document ownership/change rules |
| Reference integrity | governance/icm-reference-integrity.md | Link, routing and claim integrity |
| ICM enforcement | ../workspaces/nullwarden-engineering/ENFORCEMENT.md | Executable state transitions, evidence binding and GitHub integration gates |
| ADR index | adr/README.md | Decision records and status |
| External references | standards/external-references.md | Dated standards and research register |

## V1 plan

The ordered delivery plan is in ../v1/README.md. Phase plans are target-state contracts, not implementation evidence.

## Change control

Material changes to product scope, cryptography, vault compatibility, data model, trust boundaries, secret exposure or release criteria require a bounded ICM run, canonical contract update, ADR when consequential, compatibility/security analysis, tests and semantic audit.

## Evidence semantics

- Proposed: under evaluation, not binding.
- Accepted: decision recorded, not proof of implementation.
- Implemented: source exists on the cited revision.
- Verified: required test/inspection actually ran and evidence is recorded.
- Released: attributable artifact passed release gates.
- Historical: applies only to a named earlier revision/date.
- Not evidenced: proof absent, inconclusive or not executed.

Never describe a contract as implementation, a green compile as security audit, or an unexecuted scanner as pass.
