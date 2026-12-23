# External standards and research register

**Last reviewed:** 2026-12-23  
**Purpose:** Record primary/authoritative sources informing the proposed v1 security design. This register is not a certification statement.

| Subject | Source | Claim used | Verification posture |
|---|---|---|---|
| Argon2 specification | RFC 9106, https://www.rfc-editor.org/rfc/rfc9106.html | Defines Argon2 v1.3. First Argon2id recommendation: 2 GiB, one pass, four lanes. Second memory-constrained recommendation: 64 MiB, three passes, four lanes. | Reviewed 2026-12-23; Phase 02 must benchmark and decide explicitly |
| Password-based KDF guidance | OWASP Password Storage Cheat Sheet, https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html | Recommends Argon2id and implementation-specific parameter minimums; tune to acceptable time/memory cost | Guidance, not a substitute for RFC |
| Secrets handling | OWASP Secrets Management Cheat Sheet, https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html | Avoid environment variables where feasible due process-listing, child inheritance, crash dump and diagnostic-log exposure | Reviewed 2026-12-23 |
| Cryptographic storage | OWASP Cryptographic Storage Cheat Sheet, https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html | Algorithm maturity, key generation/storage and lifecycle considerations | Reviewed 2026-12-23 |
| Rust Argon2 | RustCrypto argon2, https://docs.rs/argon2/latest/argon2/ | Candidate Rust implementation | Exact version/features/advisories required in Phase 02 |
| Rust AEAD | RustCrypto chacha20poly1305, https://docs.rs/chacha20poly1305/latest/chacha20poly1305/ | XChaCha20-Poly1305 uses a 24-byte nonce; current documentation says no authoritative specification exists | Docs page showed 0.11.0 on 2026-12-23; compare alternatives before selection |
| Secret wrappers | secrecy, https://docs.rs/secrecy/latest/secrecy/ | Candidate explicit exposure API and redacted secret wrapper | Evaluate exact API and memory guarantees in Phase 02 |
| Zeroization | zeroize, https://docs.rs/zeroize/latest/zeroize/ | Candidate clearing primitives | Evaluate exact types and targets in Phase 02 |

## Research limitations

- RFC 9106's 64 MiB profile is the second recommendation for memory-constrained environments; its first recommendation uses 2 GiB. The Nullwarden 64 MiB candidate is not a universal security default.
- Crate documentation URLs move. Record exact versions, features, advisories and lockfile state during dependency selection.
- A documented or widely used crate is not necessarily vulnerability-free.
- XChaCha20-Poly1305 is not represented as FIPS-approved or a formally standardized IETF algorithm.
- OWASP cheat sheets are implementation guidance, not cryptographic specifications.
- No target-hardware benchmark or final KDF/cipher decision was made in this documentation run.
- Recheck standards, advisories and security claims before Phase 02 and release.

## Reverification triggers

Recheck when algorithm, KDF parameters, crate major version, platform or security claim changes.
