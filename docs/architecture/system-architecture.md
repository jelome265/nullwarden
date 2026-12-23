# System architecture

**Architecture status:** Proposed v1 target architecture, consistent with the user-specified Core/CLI and local-only boundaries. The single encrypted snapshot persistence model is accepted by the repository owner (ADR-0004); child-process execution remains subject to NW-DEC-003.  
**Deployment model:** One local CLI process; one encrypted vault file; no remote service.

## 1. Runtime topology

~~~text
Developer / operator
       |
       v
Nullwarden CLI (apps/nullwarden-cli)
  - argument parsing and help
  - hidden passphrase acquisition
  - explicit output and confirmation policy
  - child-process invocation (only if NW-DEC-003 is accepted)
       |
       v
Nullwarden Core (crates/nullwarden-core)
  - profile and secret domain types
  - use cases and validation
  - vault unlock and lifecycle
  - KDF / AEAD boundary
  - envelope codec and version checks
  - local file repository and locking
       |
       v
Local encrypted vault file
  - public version/KDF/cipher metadata
  - random salt and nonce
  - authenticated ciphertext payload
~~~

The CLI is the only planned v1 executable. Core is a Rust library with no terminal I/O, no command parsing, no process launch, and no network client. Process launch belongs in CLI only if NW-DEC-003 is accepted.

## 2. Architectural boundaries

### CLI boundary

Owns command syntax and user interaction; passphrase and secret-value acquisition; disclosure confirmations and stdout/stderr policy; OS command execution and environment assignment; exit-code mapping and human-readable messages; and platform-specific default vault path resolution.

Does not own encryption algorithms or key derivation; vault serialization rules; domain invariants or secret/profile validation; or direct manipulation of ciphertext or cryptographic metadata.

### Core boundary

Owns canonical profile and secret identifiers; domain validation and operations; KDF parameter policy and cryptographic operations; versioned envelope codec; encrypted repository semantics; input/resource limits; locking, atomic write and crash-safety behavior; and typed errors that do not contain plaintext.

Does not own terminal input/output; shell syntax; process lifecycle; telemetry transmission; cloud storage, HTTP, account, or sync behavior.

## 3. Workspace shape

V1 has two application components only:

~~~text
Cargo.toml
crates/
  nullwarden-core/
apps/
  nullwarden-cli/
~~~

Shared foundational abstractions must live inside the core until a real third consumer exists. Do not create a multi-crate framework, plugin registry, service layer, or generic adapter system without a demonstrated requirement.

## 4. Principal operations

### Initialize

1. Resolve the requested vault path.
2. Refuse to overwrite an existing vault without a dedicated destructive confirmation and validated backup path.
3. Acquire a passphrase through a no-echo terminal prompt.
4. Generate a random salt and initial vault payload.
5. Derive a key using the accepted Argon2id v1.3 construction and a Phase 02-approved profile.
6. Encrypt the payload using the accepted XChaCha20-Poly1305 construction and a fresh nonce.
7. Create the file using restrictive permissions and an atomic finalization path.
8. Verify the new file can be reopened before reporting success.

### Mutate

1. Acquire the per-vault exclusive mutation lock.
2. Read the latest file only after acquiring the lock.
3. Validate envelope version, lengths, encoding, and KDF profile before KDF work.
4. Derive the key and authenticate/decrypt.
5. Validate the requested domain operation.
6. Serialize the new complete payload within bounded limits.
7. Encrypt with a fresh nonce.
8. Write and sync a same-directory temporary file.
9. Atomically replace the vault and sync directory metadata where supported.
10. Release the lock and report success only after durable replacement is confirmed.

### Read operations and optional process delivery

The read sequence below is the target for vault access. The child-process branch applies only if NW-DEC-003 is accepted.

1. Load and validate the vault envelope.
2. Derive the key and authenticate/decrypt.
3. Select only the named profile.
4. Keep plaintext values in guarded memory for the minimum practical interval.
5. For get, write only the explicitly requested value to stdout.
6. For run, inject only the selected profile values into the child process environment.
7. Drop guarded secret buffers after use, subject to documented limitations of process/runtime copies.

## 5. Persistence strategy

ADR-0004 is accepted: v1 uses one authenticated encrypted snapshot file. Every mutation re-encrypts the complete payload with a fresh nonce. This remains appropriate only while vault size and mutation frequency are small and bounded. Do not substitute SQLite, an append-only journal, or per-entry files without new evidence and an explicit decision.

The v1 implementation must define a maximum vault file size and maximum number/size of profiles, names, and values. The chosen limits must be justified by benchmarks and denial-of-service analysis, not guessed in code. No append-only plaintext journal, SQLite database, embedded server, or sync layer is introduced.

## 6. Concurrency and durability

Atomic replacement prevents readers from observing a partially written new file; it does not by itself prevent lost updates. Concurrent mutations must be serialized by a per-vault lock. A writer must reload the latest vault after acquiring the lock.

If lock acquisition, temporary-file creation, flush, sync, rename/replace, or required directory sync fails, the command must report an error and preserve the last known valid vault. Platform differences in replacement semantics are a release-gate concern.

## 7. Network policy

The v1 executable must not require network access. Core has no network dependency. CI may access package registries and scanners, but runtime code must not call home, check for updates, upload telemetry, or fetch remote content.

## 8. Performance constraints

- Argon2id is intentionally expensive and runs once per vault unlock, not once per secret entry.
- The entire encrypted payload is loaded/decrypted for a normal operation.
- Vault size and KDF memory/time are bounded.
- Child-process lifetime determines how long injected environment values remain available to the child.
- Avoid premature caching or persistent unlock daemons; measure a real workflow before adding them.

## 9. Architecture change triggers

Revisit this architecture only when evidence shows a v1 constraint is failing, such as vault size, concurrent access, platform storage semantics, memory usage, or a new verified consumer. Cloud, sync, multi-user authorization, and new clients require a new architecture and threat-model decision; they are not small extensions to the current local boundary.
