# Nullwarden V1 delivery plan

**Release boundary:** local encrypted secrets workflow delivered by Nullwarden Core and Nullwarden CLI.  
**Status:** Phase 00 is IN PROGRESS; phases 01–08 are PLANNED. No product implementation or release is claimed.

## 1. Delivery strategy

Build the smallest useful secure vertical slice in dependency order. Research crypto and persisted-format choices before freezing a vault format. Verify Core before adding terminal flows. Confirm optional import and process-injection capabilities before treating them as binding requirements.

A phase is complete only when deliverables exist on a named revision, required checks actually ran, ICM audit/remediation/verification reports exist, and human review gates are satisfied.

## 2. Phase sequence

| Phase | Name | Primary result | Depends on |
|---|---|---|---|
| 00 | Governance and documentation baseline | ICM, canonical contracts, skills, docs integrity and phase controls | Product scope |
| 01 | Rust workspace and delivery foundation | Reproducible workspace, strict CI and supply-chain baseline | 00 |
| 02 | Cryptographic substrate | Researched/benchmarked KDF and AEAD with test vectors | 01 |
| 03 | Vault envelope and durable persistence | Versioned encrypted format, bounded reader, atomic writes and locking | 02 and accepted crypto/persistence ADRs |
| 04 | Core domain and vault operations | Accepted profile/secret model and tested Core use cases | 03 |
| 05 | CLI vault and secret management | Safe interactive init and approved secret operations | 04 |
| 06 | Optional environment workflows | Only explicitly approved import and/or process-delivery behavior | 05 and relevant product decisions |
| 07 | Security hardening and independent verification | Negative/fuzz/platform tests, control evidence and resolved findings | 02–06 |
| 08 | Release and distribution | Attributable artifacts, checksums, documentation and release gate | 07 |

Phase 07 may require remediation in an earlier phase. Re-audit implementation changes before verification.

## 3. V1 release gate

- V1 scope is implemented without unapproved expansion.
- Core/CLI boundary matches user requirement and ADR-0002.
- Crypto construction and authenticated metadata have current research, accepted decisions and test evidence.
- KDF cost is benchmarked and accepted for declared supported hardware/platforms.
- Wrong passphrase, tampering, malformed files and unknown metadata fail closed.
- File mutations are serialized and crash-safe on each supported OS.
- Passphrases and values do not appear in ordinary output, logs, errors or argv.
- Any list operation reveals names only.
- Any accepted process injection is explicit and limited to selected data.
- Any approved import is bounded, deterministic, non-executable and atomic.
- Real-boundary negative tests and required scanners pass on the release revision.
- Independent semantic security audit has no unresolved release-blocking findings.
- Endpoint, memory, process-environment, rollback, recovery and deletion limits are documented.
- Artifact has source revision, workflow, toolchain, lockfile identity, checksum and provenance where supported.
- Human release approval is recorded.

## 4. Phase execution protocol

Each phase contains PLAN.md, CONTEXT.md, references and output folders. Plans govern sequencing, not proof of completion. Use ICM stages 01–09 for each bounded implementation run.

## 5. Work status

| Phase | Status | Evidence |
|---|---|---|
| 00 Governance/docs | IN PROGRESS | Clean-runner checks pass (run 51311070190); separate reviewer and fresh-agent cold-start remain open |
| 01–08 | PLANNED | No product implementation/verification evidence yet |

Update status only with revision-bound evidence and required human review.
