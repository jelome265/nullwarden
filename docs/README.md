# Canonical documentation index

This directory is the authority for Nullwarden product, architecture, security, engineering, and governance decisions. It defines intended system behavior; implementation status is established only by source code and revision-bound verification evidence.

## Source-of-truth hierarchy

When documents disagree, resolve the conflict in this order:

1. Applicable law or binding security requirement, if a relevant jurisdiction or obligation is actually in scope.
2. Current primary specification for a cryptographic primitive, protocol, operating-system API, or dependency.
3. Approved product decision and v1 scope.
4. Security architecture, cryptography/key-management, and threat-model contracts.
5. System architecture, data model, file-format, and CLI contracts.
6. Testing, dependency, release, and operations contracts.
7. Accepted architecture decision records (ADRs).
8. ICM routing/context documents.
9. Implementation convenience, comments, and informal discussion.

A higher-ranked source wins only for the subject it governs. External specifications do not independently decide product scope. An ADR cannot override an applicable security requirement. A test or implementation cannot silently weaken a governing contract.

## Canonical documents

| Subject | Canonical location | Authority |
|---|---|---|
| Product definition | product/product-definition.md | Product intent and user/job hypotheses |
| Open product/architecture decisions | product/open-decisions.md | Confirmed boundaries, proposals and human decisions |
| V1 scope | product/v1-scope.md | User-decided boundaries and proposed capability set |
| Terminology | product/glossary.md | Shared definitions |
| System architecture | architecture/system-architecture.md | Component and runtime boundaries |
| Data model | architecture/data-model.md | Vault plaintext domain shape |
| Vault file format | architecture/vault-file-format.md | Persisted encrypted envelope contract |
| Threat model | security/threat-model.md | Assets, attackers, assumptions and residual risk |
| Cryptography | security/cryptography-and-key-management.md | KDF, AEAD, key lifecycle and cryptographic constraints |
| Security controls | security/security-control-register.md | Stable security-control IDs and traceability |
| CLI exposure | security/cli-secret-exposure.md | Terminal, process and environment-variable disclosure |
| Verification | engineering/testing-strategy.md | Test authenticity and evidence requirements |
| Rust standards | engineering/rust-engineering-standard.md | Code quality and language policy |
| Non-functional requirements | engineering/non-functional-requirements.md | Security, durability, performance and resource targets |
| Errors and logging | engineering/error-and-logging.md | Failure and disclosure semantics |
| Supply chain | engineering/dependency-and-supply-chain.md | Dependency, CI and artifact trust |
| Documentation authority | governance/documentation-authority.md | Document ownership and change rules |
| Reference integrity | governance/icm-reference-integrity.md | Link, routing and claim integrity |
| External references | standards/external-references.md | Dated research and standards record |

## V1 plan

The ordered execution contract is under [v1/](../v1/README.md). Phase documents are target-state plans until their exit evidence is produced. Phase completion must not be inferred from a checked box, a commit, or the existence of a document.

## Change control

Material changes to product scope, cryptographic algorithms, vault compatibility, data model, trust boundaries, CLI disclosure behavior, or release criteria require:

- a bounded ICM run;
- an updated canonical contract;
- an ADR when the change alters a consequential design choice;
- migration/compatibility analysis where persisted vaults are affected;
- tests and evidence appropriate to the changed control;
- semantic audit and explicit disposition of residual risk.

## Evidence semantics

Use these states consistently:

- **Proposed:** an idea under evaluation; not binding.
- **Accepted:** a documented decision; not proof of implementation.
- **Implemented:** source exists on the cited revision.
- **Verified:** the relevant test or inspection actually ran and its evidence is recorded.
- **Released:** a tagged, attributable artifact passed the release gates.
- **Historical:** accurate only for a named prior revision or date.
- **Not evidenced:** proof is absent, inconclusive, or not executed.

Never describe a contract as an implementation, a green compile as a security audit, or an unexecuted scanner as a pass.
