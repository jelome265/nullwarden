# ADR-0003: V1 cryptographic construction

**Status:** Proposed — pending Phase 02 research, benchmark and repository-owner approval  
**Date:** 2026-12-23  
**Decision owner:** Repository owner (approval pending)

## Context

The vault must protect a local encrypted snapshot against offline file acquisition. Users supply a memorable passphrase, so a fast general-purpose hash is not suitable for deriving the encryption key. The chosen AEAD needs confidentiality and integrity with random per-write nonces.

## Proposed decision

Use Argon2id v1.3 for passphrase-based key derivation; 16-byte cryptographically random salt; a 32-byte derived key; XChaCha20-Poly1305 authenticated encryption; a 24-byte fresh random nonce for every encryption; authenticated associated data binding the format version and cryptographic metadata; secret-aware memory wrappers and best-effort zeroization.

The initial KDF candidate is Argon2id with 65,536 KiB memory, three passes, and four lanes. It must be benchmarked on the supported platform matrix before release.

## Rationale

Argon2id is specified in RFC 9106 and is designed as a memory-hard function. XChaCha20-Poly1305 is available in maintained RustCrypto implementations and uses a 192-bit nonce. Its lack of an authoritative standards-track specification and lack of FIPS validation are explicit trade-offs. Nullwarden v1 makes no FIPS claim.

## Consequences

The KDF configuration is versioned and selected by an allowlisted profile identifier. The vault must never accept arbitrary unbounded KDF costs from its input file. Cipher and format changes require explicit migration logic.

## Rejected alternatives

- Plain SHA-256 or another fast hash: unsuitable for passphrase-derived encryption keys.
- Bespoke encryption or custom nonce construction: prohibited.
- Random nonce reuse: prohibited.
- A claim of FIPS compliance: unsupported by this construction.

## Release gate

Phase 02 benchmarks unlock latency and memory; tests verify the crate implementation against published vectors and tamper cases. If measured performance is unacceptable, change this ADR before implementing the persisted v1 format.
