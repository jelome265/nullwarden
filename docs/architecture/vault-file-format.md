# Proposed vault file format

**Status:** Candidate format only. The underlying cryptographic construction (ADR-0003) and single-snapshot persistence model (ADR-0004) are accepted by the repository owner. This document is not a frozen v1 serialization contract. Refine and validate it before implementing persistent vault data.

## 1. Goals

The persisted format must provide confidentiality of every profile name, secret name, and secret value; authentication of ciphertext and security-relevant public metadata; explicit format and algorithm versioning; bounded parsing and KDF resource use; deterministic rejection of malformed or unsupported data; and compatibility diagnostics that never expose secret contents.

## 2. Envelope model

The current proposal is a compact UTF-8 JSON envelope. The example below is illustrative only; field names and serialization are not stable until the format contract is finalized. The accepted cryptographic construction is Argon2id v1.3 with XChaCha20-Poly1305; the exact dependency versions and KDF profile remain subject to Phase 02 evidence. The exact field definitions must derive from versioned Rust types, not hand-written string concatenation.

~~~json
{
  "format": "nullwarden-vault",
  "format_version": 1,
  "kdf": {
    "id": "argon2id-v1",
    "salt": "BASE64_16_BYTES"
  },
  "aead": {
    "id": "xchacha20poly1305-v1",
    "nonce": "BASE64_24_BYTES",
    "ciphertext": "BASE64_CIPHERTEXT_AND_TAG"
  }
}
~~~

The example is structural and contains no real vault data. KDF parameters are selected by a recognized profile identifier rather than accepted as arbitrary attacker-controlled costs. A profile identifier resolves to a compiled, supported parameter set.

## 3. Public and encrypted information

Public envelope fields: format identifier and format version; recognized KDF profile identifier; random KDF salt; AEAD algorithm identifier; random nonce; ciphertext length.

Encrypted payload: vault identifier; payload schema version; profile names; secret names; secret values; and any future user metadata explicitly accepted into the encrypted payload.

No secret value, profile name, or secret name may be copied to public metadata, filenames, log messages, or diagnostic comments.

## 4. Associated data

The AEAD associated-data bytes bind a fixed Nullwarden domain-separation label, format version, KDF profile identifier, salt, cipher identifier, and any other security-relevant header field. Encode associated data with an unambiguous fixed-order binary encoding and explicit lengths. Do not rely on JSON property order or re-serialized JSON as a canonical representation.

Any change to an authenticated header field must cause authentication failure. The nonce is supplied to the AEAD operation and must be validated to the exact algorithm-specific length.

## 5. Length and validation gates

Before KDF execution:
1. enforce the maximum envelope byte length;
2. parse only the bounded public envelope;
3. require the expected format identifier;
4. reject unsupported versions and algorithms;
5. decode salt and nonce with strict Base64 validation;
6. require exact salt and nonce lengths;
7. resolve the KDF profile from a fixed allowlist;
8. enforce a minimum ciphertext/tag length and maximum payload size.

After decryption:
1. reject authentication failure without returning partial plaintext;
2. deserialize the bounded plaintext payload;
3. validate schema version, profile count, secret count, name grammar, value encoding, and aggregate limits;
4. make the complete domain object available only after all checks pass.

## 6. Nonce and rewrite rules

Each successful encryption must use a fresh cryptographically random nonce of the required size. Never reuse a nonce for a different plaintext under the same key. The v1 implementation must source randomness from the operating system CSPRNG and fail closed when secure randomness is unavailable.

A mutation rewrites the complete snapshot with a fresh nonce. Tests must cover repeated writes, random-source failure, and tampering.

## 7. Compatibility and migrations

- The format version is separate from the plaintext payload schema version.
- A reader must reject unsupported versions before attempting an unsafe interpretation.
- A future reader may support older versions through explicit migration code and test vectors.
- Migration must decrypt, validate, transform, re-encrypt using a fresh nonce, and atomically replace only after success.
- A failed migration preserves the source vault.
- There is no promise of automatic downgrade or lossy fallback.

## 8. Rollback and deletion limitations

AEAD protects content integrity and bound metadata but does not detect deletion of the entire file or restoration of an older valid encrypted snapshot. V1 has no trusted monotonic counter or remote witness; rollback detection is not claimed.

Deleting a secret from the current snapshot does not erase historical filesystem blocks or user-created backups. These limits belong in user documentation and release notes.
