# ADR-0003 approval amendment — 2026-12-23

**Applies to:** ADR-0003, Argon2id and XChaCha20-Poly1305 cryptographic construction  
**Decision:** Accepted  
**Decision owner:** Repository owner  
**Approval date:** 2026-12-23

## Amendment

The repository owner explicitly approved ADR-0003 on 2026-12-23. This amendment changes the ADR's decision status from Proposed to Accepted, effective on the approval date. It supersedes any earlier status wording that describes ADR-0003 as proposed or awaiting owner approval.

The accepted construction is the one specified in ADR-0003: Argon2id v1.3 for passphrase-based key derivation and XChaCha20-Poly1305 for authenticated encryption. This amendment does not change the ADR's technical scope or silently accept additional algorithms, formats, parameters, dependency versions, or product capabilities.

## Remaining gates

Acceptance is a product/architecture decision, not implementation or security evidence. Phase 02 must still:

- review current primary specifications and maintained Rust crate documentation;
- select exact dependency versions after maintenance, advisory, compatibility and feature review;
- benchmark the candidate Argon2id profile on the supported hardware/platform matrix;
- validate known-answer/test vectors and wrong-passphrase/tamper rejection;
- verify bounded KDF profile handling and authenticated metadata;
- complete the required independent security review before release.

The candidate vault envelope is not frozen by this amendment. Any change to the accepted construction requires a new explicit decision and compatibility/security analysis.
