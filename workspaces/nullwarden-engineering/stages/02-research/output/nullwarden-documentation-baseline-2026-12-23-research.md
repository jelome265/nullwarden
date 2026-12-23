# Research memo — Nullwarden documentation baseline

**Run ID:** nullwarden-documentation-baseline-2026-12-23  
**Retrieval date:** 2026-12-23  
**Disposition:** external research required for crypto direction and secret delivery; exact dependency/algorithm decisions deferred to Phase 02.

| Topic | Source | Finding | Decision impact |
|---|---|---|---|
| Argon2id | RFC 9106, https://www.rfc-editor.org/rfc/rfc9106.html | First Argon2id recommendation: 2 GiB, one pass, four lanes. Second memory-constrained recommendation: 64 MiB, three passes, four lanes. | 64 MiB is a constrained-memory candidate, not a universal default. Benchmark multiple profiles on target hardware. |
| Environment variables | OWASP Secrets Management Cheat Sheet, https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html | Avoid environment variables where feasible due process-listing, child inheritance, crash dumps and diagnostic logs. | Proposed process injection is a compatibility convenience, not confidential IPC. |
| XChaCha20-Poly1305 | RustCrypto docs, https://docs.rs/chacha20poly1305/latest/chacha20poly1305/ | 24-byte nonce variant; docs say no authoritative specification exists. The page showed crate 0.11.0 at retrieval. | Candidate only. Compare alternatives and inspect exact release/features/advisories before format freeze. |

## Analysis

The KDF profile must be a bounded allowlisted identifier. Arbitrary KDF cost fields from an untrusted file are prohibited. The 64 MiB profile follows RFC 9106's second recommendation, not its first.

XChaCha has implementation support and an extended nonce, but its standardization status is a trade-off. Phase 02 should compare IETF ChaCha20-Poly1305 and AES-GCM-SIV where relevant before selection.

Environment variables may propagate to descendants and be visible to same-user or privileged observers. No alternative OS channel is selected; none is automatically safer or portable.

## Limitations

No benchmarks, dependency advisory review, OS process tests or cryptographic implementation were performed. Crate documentation is mutable. OWASP is implementation guidance, not a cryptographic standard. This memo is focused research, not independent cryptographic analysis.

## Next gate

Phase 02 refreshes current standards/advisories, compares AEAD options, benchmarks KDF profiles and records the approved decision in an ADR before persistent format freeze.
