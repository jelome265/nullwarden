# Phase 03 — Vault format and durable persistence

**Status:** Planned  
**Goal:** Create a strict, versioned encrypted file format and a safe local repository implementation.

## Preconditions

- Phase 02 cryptographic substrate is verified and ADR-0003 is accepted.
- ADR-0004 is explicitly accepted before implementing the single-snapshot strategy.
- docs/architecture/vault-file-format.md is updated to the accepted construction.
- Supported filesystems/OS semantics are declared for release testing.

## Scope

- Public envelope parser/encoder;
- encrypted payload serializer;
- maximum file/payload limits;
- exact version and algorithm profile validation;
- per-vault exclusive mutation lock;
- restrictive file creation;
- same-directory temporary encrypted write and atomic replacement;
- failure and crash-consistency tests.

## Work breakdown

1. Select the serialization representation and ensure duplicate keys/ambiguous encodings are rejected.
2. Define exact format fields, encoding, binary AAD encoding, length rules and algorithm identifier registry.
3. Validate total envelope bytes before parsing, then metadata sizes/identifiers before KDF work.
4. Enforce exact salt, nonce and tag lengths; reject unknown version and KDF profile before KDF.
5. Ensure no profile name or secret name leaks into public envelope metadata or file name.
6. Deserialize authenticated plaintext only after successful AEAD verification and bounded payload parse.
7. Define aggregate limits for profiles, secret count, key/value size and total plaintext payload. Justify with resource testing.
8. Implement create/read/update operations around a single encrypted snapshot.
9. Acquire cross-process exclusive lock before reading for mutation; re-read latest state after lock acquisition.
10. Write encrypted bytes to a unique same-directory temporary file with restrictive permissions; flush and sync; atomically replace; sync parent directory where supported.
11. Handle stale temporary files safely; never treat a temp file as the canonical vault.
12. Define Windows and Unix replace/permission semantics and test them independently.
13. Inject filesystem failures at each write/sync/replace boundary and prove old vault remains valid.
14. Add bounded fuzzing/property tests for envelope parsing and serialization.

## Security controls

Primary: NW-SEC-001, NW-SEC-002, NW-SEC-005, NW-SEC-006, NW-SEC-010.

## Required evidence

- file-format test vectors and serialized fixture containing synthetic values only;
- malformed, truncated, oversized, duplicate-key and unknown-version test corpus;
- metadata tamper and wrong-key rejection;
- lock contention and concurrent writer lost-update tests;
- permission tests on each supported OS;
- failure injection for create, temp write, flush, sync, replace and directory sync;
- crash/restart test confirming last valid file;
- fuzz/property run configuration, time limits and actual results.

## Exit criteria

A valid vault round-trips; tampered/malformed files never release plaintext; KDF metadata is bounded; every successful rewrite has fresh nonce; concurrent mutations do not silently lose updates; a failed mutation leaves the prior valid vault readable; file permissions and platform limitations are documented.

## Deferred

Domain profile/secret operations are Phase 04. Import is Phase 06. No append-only journal, SQLite, file-per-secret layout, sync or backup service is added.
