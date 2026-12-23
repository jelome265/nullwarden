# Testing and verification strategy

## 1. Evidence principle

A test is evidence only for the implementation path and assertion it actually executes. A passing compile, generic unit-test count, code-coverage percentage, or green CI badge does not prove cryptographic safety or secret non-disclosure.

Every material requirement must map to implementation path; direct test or inspection; expected result and protected side effect; actual command and result; source revision; and known limitation.

## 2. Test layers

### Core unit tests

Test identifier validation, profile invariants, deterministic domain behavior, envelope lengths, version handling, serialization rejection, and error categories.

### Cryptographic tests

Use published test vectors where applicable. Test round-trip encryption/decryption, wrong passphrase, random salt and nonce uniqueness assumptions, ciphertext modification, nonce/tag tampering, AAD tampering, invalid lengths, and random-source failure. Never test only a home-grown round trip.

### Persistence integration tests

Use real temporary directories and real filesystem operations. Test first creation, overwrite refusal, restrictive permissions, lock contention, concurrent writers, atomic replacement, read-after-write, disk-full or simulated write failures where practical, rename errors, and cleanup of abandoned temporary files.

### CLI integration tests

Execute the real binary with synthetic input. Capture stdout/stderr and inspect process arguments. Prove that list and ordinary errors do not contain canary values. Test explicit reveal separately. Execute a real harmless child process and assert exact environment visibility.

### Cross-platform tests

Run the supported OS matrix. File permissions, atomic replacement, process environment case sensitivity, path resolution, hidden terminal input, and child exit behavior are platform-sensitive.

### Fuzz/property tests

Fuzz the untrusted vault-envelope and dotenv parsers with strict size/time bounds. Property tests cover serialization round trips and validation invariants. A parser panic or uncontrolled allocation is a defect.

### Security/adversarial tests

Challenge wrong passphrases, malformed headers, extreme sizes, tampering, path confusion, symlink-sensitive writes, concurrent updates, unwanted output, profile-selection mistakes, import ambiguity, and child-process inheritance. Use synthetic values and disposable directories.

## 3. No mock security boundaries

Security integration tests must exercise real crypto, real file I/O, real argument handling, and real child-process behavior. Do not replace the cryptographic or filesystem boundary with a fake and then claim end-to-end proof. Small deterministic test seams may be used for pure domain behavior, but they must not stand in for the security boundary.

## 4. Failure matrix

| Failure | Required outcome |
|---|---|
| Wrong passphrase | Generic unlock failure; no plaintext |
| Invalid KDF profile | Reject before KDF allocation |
| Invalid nonce/salt length | Reject before crypto |
| AEAD tag mismatch | No plaintext returned |
| Unsupported version | Explicit incompatibility error |
| Malformed payload | No partial domain object |
| Lock timeout | No mutation |
| Temp write/sync failure | Old vault remains valid |
| Replace failure | Old vault remains valid |
| Randomness unavailable | No encryption/write |
| Child spawn failure | No secret values in error |
| Invalid dotenv file | No partial import |
| Oversized input | Bounded rejection |

## 5. Test authenticity

The test must execute the target boundary, establish realistic preconditions, assert the security property, and be revision-bound. A test name containing security, a mocked crypto provider, an expected-status-only assertion, a skipped test, or a snapshot of documentation is not proof.

## 6. Required gates

Before release:
- formatting and compiler checks;
- strict Clippy;
- unit and integration test suites;
- cross-platform CI for every supported target;
- dependency/advisory and license/source policy checks;
- secret scanning;
- SAST appropriate to Rust source;
- parser fuzz/property campaign required by the phase risk assessment;
- independent semantic and security audit;
- exact revision-bound verification report;
- release artifact checksum and provenance evidence.

A scanner that is skipped, crashed, stale, or inapplicable without documented rationale is not a pass.
