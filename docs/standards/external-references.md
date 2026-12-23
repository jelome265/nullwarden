# External standards and research register

**Last reviewed:** 2026-12-23  
**Purpose:** Record primary or authoritative references used by the v1 cryptographic and secret-handling design. This register is not a certification statement.

| Subject | Source | Claim used | Verification posture |
|---|---|---|---|
| Argon2 specification | RFC 9106, https://www.rfc-editor.org/rfc/rfc9106.html | Defines Argon2 v1.3; Argon2id combines data-independent and data-dependent passes; gives recommended configurations including a 64 MiB / 3-pass / 4-lane option for constrained memory | Reviewed 2026-12-23; recheck before cryptographic implementation/release |
| Password-based KDF guidance | OWASP Password Storage Cheat Sheet, https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html | Recommends Argon2id and gives minimum configurations; parameters must be balanced and benchmarked | Reviewed 2026-12-23; guidance, not a substitute for RFC |
| Secrets handling | OWASP Secrets Management Cheat Sheet, https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html | Secrets lifecycle and risks of environment variables, including process inheritance and diagnostic exposure | Reviewed 2026-12-23 |
| Cryptographic storage | OWASP Cryptographic Storage Cheat Sheet, https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html | Algorithm maturity, key generation, key storage, separation, and rotation considerations | Reviewed 2026-12-23 |
| Rust Argon2 implementation | RustCrypto argon2 crate, https://docs.rs/argon2/latest/argon2/ | Candidate maintained Rust implementation of Argon2id | Version and advisory review required during Phase 02 |
| Rust AEAD implementation | RustCrypto chacha20poly1305 crate, https://docs.rs/chacha20poly1305/latest/chacha20poly1305/ | Candidate implementation of ChaCha20-Poly1305 and XChaCha20-Poly1305; XChaCha uses 24-byte nonce; docs note no authoritative specification | Version, compatibility, and advisory review required during Phase 02 |
| Rust secret wrappers | secrecy crate, https://docs.rs/secrecy/latest/secrecy/ | Explicit exposure API and redacted/zeroized secret wrappers; does not provide advanced memory locking | Evaluate API/feature compatibility in Phase 02 |
| Memory zeroization | zeroize crate, https://docs.rs/zeroize/latest/zeroize/ | Compiler-resistant memory clearing primitives | Evaluate types and target support during Phase 02 |

## Research limitations

- The Rust crate pages are moving documentation URLs; exact crate versions must be recorded from Cargo.lock after dependency selection.
- A crate being documented or widely used does not establish that it is vulnerability-free.
- XChaCha20-Poly1305 is not represented as FIPS-approved or as a formally standardized IETF algorithm.
- OWASP cheat sheets are implementation guidance, not cryptographic specifications.
- Any change to algorithm selection, KDF parameters, supported platform, or security claims requires a fresh research check and an ADR update.

## Reverification triggers

Recheck this register before Phase 02 dependency selection, before release, and whenever an advisory, specification revision, crate major version, or security claim changes.
