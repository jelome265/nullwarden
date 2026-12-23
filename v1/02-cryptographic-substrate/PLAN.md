# Phase 02 — Cryptographic substrate

**Status:** Planned  
**Goal:** Select, benchmark and correctly integrate the v1 KDF, AEAD, randomness and secret-memory libraries before encrypted user data is persisted.

## Preconditions

- Phase 01 workspace and supply-chain gates are verified.
- Current authoritative RFC and crate documentation are rechecked.
- Exact candidate crate versions, features, advisories and licenses are recorded in the ICM research output.

## Scope

- Argon2id v1.3 password-based KDF.
- XChaCha20-Poly1305 AEAD (or an ADR-approved replacement after review).
- OS CSPRNG salt and nonce generation.
- Secret wrappers and best-effort memory zeroization.
- Key derivation and encrypt/decrypt primitives within Core.
- Test vectors and benchmarks.

## Work breakdown

1. Revalidate RFC 9106 and current OWASP guidance. Distinguish normative specification from implementation guidance.
2. Review RustCrypto argon2, chacha20poly1305, secrecy, zeroize, and randomness crate options. Record package version, license, maintenance, advisory state, unsafe surface and target support.
3. Pin a candidate set and commit Cargo.lock. Use only required features.
4. Implement a fixed KDF profile registry. No vault input may specify arbitrary memory, iterations or parallelism.
5. Generate a unique 16-byte random salt for each vault initialization or passphrase change.
6. Derive a 32-byte encryption key with the selected Argon2id profile after the KDF decision is accepted.
7. Generate a fresh 24-byte random nonce for each XChaCha20-Poly1305 encryption.
8. Implement encrypt/decrypt with an explicit associated-data byte contract and domain separation.
9. Keep passphrase/key/plaintext in secret-aware types; redact Debug; minimize clones; apply zeroization where supported.
10. Add published known-answer test vectors, round trips, wrong key/passphrase, tamper, AAD, invalid length and randomness-failure tests.
11. Benchmark KDF latency and memory on candidate target platforms after the Phase 01 support-matrix investigation. Do not imply Windows/Linux/macOS are committed support targets. Choose a profile only after measured evidence and owner approval.
12. Run dependency and source scanning after dependency lock.

## Security controls

Primary: NW-SEC-001, NW-SEC-002, NW-SEC-003, NW-SEC-006, NW-SEC-009, NW-SEC-010.

## Required evidence

- current standards/library research with date and exact versions;
- benchmark methodology, platform, toolchain, median/tail observations and memory use;
- vector provenance and actual passing vector tests;
- tampering tests for ciphertext, nonce, salt, KDF identifier and associated metadata;
- proof unknown KDF profile is rejected before expensive work;
- inspection that secret formatting and errors redact values;
- cargo audit/deny, secret scan and SAST results.

## Exit criteria

Algorithm and parameter policy is accepted in ADR-0003. Core crypto module passes known-answer, round-trip and negative tests. The KDF profile is fixed/allowlisted and benchmarked. Randomness failure fails closed. Exact dependency set and residual risks are documented.

## Deferred

Vault envelope and file durability are Phase 03. CLI prompt behavior is Phase 05. This phase must not invent recovery keys, cloud key storage, OS keychain integration, or persistent unlocked sessions.
