# Nullwarden V1 delivery plan

**Release boundary:** one local encrypted vault workflow delivered by Nullwarden Core and Nullwarden CLI.  
**Status:** Planned. No phase is marked implemented or verified by this plan.

## 1. Delivery strategy

The v1 sequence deliberately builds the smallest secure vertical slice in dependency order. Cryptography and format decisions are resolved before persistent vault data is released. Core behavior is proven before CLI workflows are layered on top. Import and process injection are implemented only after secret input, disclosure, and persistence boundaries exist.

A phase is complete only when its deliverables exist on a named revision, its required checks have actually run, its ICM audit/remediation/verification artifacts are recorded, and the human review gates declared by the stage are satisfied.

## 2. Phase sequence

| Phase | Name | Primary result | Depends on |
|---|---|---|---|
| 00 | Governance and documentation baseline | ICM, canonical contracts, skills, docs integrity and phase controls | Product scope |
| 01 | Rust workspace and delivery foundation | Reproducible workspace, strict CI and supply-chain baseline | 00 |
| 02 | Cryptographic substrate | Benchmarked Argon2id/AEAD implementation and test vectors | 01 |
| 03 | Vault envelope and durable persistence | Versioned encrypted file format, bounded reader, atomic writes and lock | 02 |
| 04 | Core domain and vault operations | Profile/secret invariants and tested Core use cases | 03 |
| 05 | CLI vault and secret management | Safe interactive init, profile/secret CRUD, get/list behavior | 04 |
| 06 | Developer environment workflows | Strict dotenv import and selected-profile child-process injection | 05 |
| 07 | Security hardening and independent verification | Negative/fuzz/platform tests, control evidence and resolved findings | 02–06 |
| 08 | Release and distribution | Attributable artifacts, checksums, docs, support policy and release gate | 07 |

Phase 07 may discover remediation that requires returning to an earlier phase. This is not a reason to skip re-audit.

## 3. V1 release gate

All must be true:
- v1 scope is implemented without unapproved expansion;
- Core/CLI boundary matches ADR-0002;
- encryption and authenticated metadata match the accepted algorithm/format contract;
- KDF cost profile is benchmarked and accepted for every supported platform;
- incorrect passphrase, tampering, malformed files and unknown metadata fail closed;
- file writes are serialized and crash-safe on each supported OS;
- no secret values or passphrases appear in ordinary output, logs, errors or argv;
- list operations disclose names only;
- process injection is explicit and limited to the selected profile;
- dotenv import is bounded, non-executable, deterministic and atomic;
- real-boundary negative tests pass;
- required scanners complete against the release revision;
- independent semantic security audit has no unresolved release-blocking finding;
- documentation accurately states endpoint, memory, process-environment, rollback, recovery and deletion limitations;
- release artifact has a source revision, workflow, toolchain, lockfile identity, checksum and provenance evidence where supported;
- human release approval is recorded.

## 4. Phase execution protocol

Each phase folder contains:
- `PLAN.md`: phase contract and detailed work breakdown;
- `CONTEXT.md`: phase-specific context and evidence routing;
- `output/`: run artifacts, reports and verification evidence;
- `references/`: phase-specific checklists or templates where needed.

The phase plan is normative for sequencing and acceptance, but source code and execution evidence determine implementation status. Use ICM Stage 01–09 for each implementation run. A phase may contain multiple ICM runs; do not create one oversized run for the entire phase.

## 5. Work status

| Phase | Status | Evidence |
|---|---|---|
| 00–08 | PLANNED | No verified phase completion at baseline |

Update this table only with a revision-bound phase completion report and audit/verification references. Do not mark a phase complete because its documentation exists.
