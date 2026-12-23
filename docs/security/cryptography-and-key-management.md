# Cryptography and key management

**Status:** Proposed v1 design direction; algorithm choice, crate versions and parameter performance require Phase 02 validation and explicit decision.

## 1. Design requirements

- Use standardized or widely reviewed cryptographic constructions from maintained libraries.
- Do not implement cryptographic primitives, random generators, password hashing, or ad hoc encryption.
- Separate passphrase input, key derivation, authenticated encryption, and envelope encoding.
- Use fresh OS-generated salt and nonce values.
- Authenticate security-relevant metadata.
- Reject unknown algorithms and KDF profiles before expensive operations.
- Keep keys and plaintext values out of ordinary formatting, logs, errors, and telemetry.
- Make cryptographic version changes explicit and migration-tested.

## 2. V1 algorithm direction

| Purpose | V1 direction | Required properties |
|---|---|---|
| Passphrase KDF | Argon2id, version 1.3 | Memory-hard, unique random salt, fixed bounded profile |
| KDF salt | 16 random bytes | Stored with public envelope metadata |
| Derived key | 32 bytes | Dedicated to vault AEAD |
| Authenticated encryption | XChaCha20-Poly1305 | 256-bit key, 24-byte nonce, authentication tag |
| Nonce | 24 OS-CSPRNG bytes per encryption | Fresh for every vault rewrite |
| Memory hygiene | secrecy/zeroize or equivalent reviewed wrappers | Redacted formatting and best-effort zeroization |

XChaCha20-Poly1305 is selected for its extended 192-bit nonce and suitability for random nonce generation. Its use is not a claim of NIST approval or FIPS validation. The current RustCrypto crate documentation describes the 24-byte XChaCha nonce and notes that the construction does not have an authoritative specification; this limitation must remain visible in the ADR and any future interoperability decision.

## 3. Argon2id parameter policy

RFC 9106 gives a recommended Argon2id configuration for memory-constrained systems of 64 MiB, three passes, and four lanes. OWASP's Password Storage guidance provides lower minimum configurations, including 19 MiB, two passes, and one lane. These are reference points, not substitutes for benchmarking the target hardware.

The v1 candidate profile is:
- algorithm: Argon2id v1.3;
- memory: 65,536 KiB;
- passes: 3;
- lanes: 4;
- output: 32 bytes;
- salt: 16 bytes.

Phase 02 must benchmark unlock latency and peak memory on the supported platform matrix. Any adjustment must be recorded as an accepted policy change before release. Parameter choice must balance offline-guessing cost with reliable local usability.

The vault stores a profile identifier, not arbitrary memory/pass/lane values. The reader maps that identifier to an allowlisted compiled configuration. Unknown identifiers fail before KDF execution. This prevents an attacker from supplying extreme costs in a crafted vault file.

## 4. Key derivation flow

~~~text
hidden passphrase input
        |
        v
Argon2id(passphrase, random salt, approved profile)
        |
        v
32-byte derived key
        |
        v
XChaCha20-Poly1305 decrypt/encrypt
~~~

The passphrase is not stored, hashed into a separate verifier, placed in command arguments, exported as a process variable, or written to a configuration file. A successful AEAD authentication is the proof that the derived key is correct.

## 5. Associated data and domain separation

Use a fixed domain label such as NULLWARDEN_VAULT_V1 and an unambiguous binary encoding to bind the format version, KDF profile identifier, salt, cipher identifier, and other security-relevant header metadata. Never concatenate variable-length values without explicit lengths. Do not rely on JSON key ordering.

The nonce is provided to the AEAD operation and must have the exact required size. Every encrypted rewrite uses a new randomly generated nonce.

## 6. Key lifetime and memory

- Derive the key only after bounded envelope validation.
- Keep the derived key scoped to one operation/unlock session.
- Keep plaintext payload and secret values in secret-aware wrappers where practical.
- Avoid unnecessary clones and conversions to ordinary String/Vec buffers.
- Redact Debug implementations for secret-bearing types.
- Zeroize owned buffers on drop where the library's documented guarantees apply.
- Do not claim that zeroization removes copies made by the allocator, compiler, OS, terminal, child process, swap, or crash dump.
- Do not use unsafe memory locking in v1 without a separately reviewed platform-specific requirement.

## 7. Passphrase changes and recovery

Changing the passphrase requires decrypting the current vault and re-encrypting the payload with a fresh salt and nonce using the new passphrase. The operation must be atomic and preserve the previous vault on failure.

There is no passphrase reset, recovery key, vendor escrow, or master-key recovery in v1. Losing the passphrase means the encrypted vault cannot be recovered by Nullwarden. This must be stated clearly before vault initialization.

## 8. Algorithm agility

The format includes versioned algorithm identifiers and a recognized KDF profile identifier. Future algorithm changes require a threat/compatibility review; a new ADR and format policy; read support for the old version where safe; migration test vectors and corrupted-input tests; atomic migration with source preservation; and independent security audit.

Never silently change a cipher or reinterpret old metadata.

## 9. Library selection and external evidence

Phase 02 must select exact crate versions using current crate documentation, maintenance status, advisory history, Rust version compatibility, feature flags, unsafe-code review where practical, transitive dependencies, and test-vector behavior. Candidate RustCrypto references are recorded in standards/external-references.md. Cargo.lock becomes the authoritative resolved dependency set after implementation begins.
