# Nullwarden Security Engineering Skill

**Skill ID:** security-engineering  
**Scope:** Defensive security of Core, CLI, cryptography, vault persistence, secret handling, build and release.  
**Required:** Every security-relevant ICM run.  
**Authority:** docs/security/security-control-register.md and the applicable canonical contracts.

## 1. Mission

Make security properties executable and evidenced. The required chain is:

~~~text
asset / threat
 -> security requirement
 -> control ID
 -> implementation
 -> positive + negative test
 -> scanner/evidence
 -> remediation
 -> re-test / re-scan
 -> independent audit
 -> verification
~~~

A contract is not code. A scanner run does not prove an untested boundary. A green test that does not execute the real boundary is not security evidence.

## 2. Applicability

Apply when changes affect passphrases, secret values, cryptography, KDF metadata, random numbers, vault parsing, file paths or permissions, locking, atomic writes, import, process execution, stdout/stderr, errors, dependencies, CI, build or release artifacts.

If applicability is uncertain, record security_relevant=yes until investigated.

## 3. Mandatory principles

- Use reviewed crypto libraries; never design primitives.
- Validate envelope lengths, format identifiers and KDF profile before expensive KDF work.
- Use AEAD and authenticate security-sensitive metadata.
- Use fresh random nonces per encryption under the same key.
- Reject wrong passphrases and tampered ciphertext without partial plaintext.
- Never log, Debug-print, put in argv, or ordinarily output passphrases/values/derived keys.
- Avoid unnecessary clones; use secret-aware wrappers and best-effort zeroization with realistic guarantees.
- Preserve the previous valid vault across failed writes and migrations.
- Serialize concurrent mutations and reload after lock acquisition.
- Use bounded parsing, allocation, file sizes, import input and process output handling.
- Treat the operating system and child process as part of the trust boundary.
- Do not claim endpoint compromise protection, forensic erasure or rollback resistance.

## 4. Control mapping

Preserve and apply the IDs in docs/security/security-control-register.md:

| ID | Objective |
|---|---|
| NW-SEC-001 | Encrypted vault confidentiality at rest |
| NW-SEC-002 | AEAD and authenticated metadata integrity |
| NW-SEC-003 | Passphrase/key not exposed via argv, storage or logs |
| NW-SEC-004 | No unintended secret disclosure via output/errors |
| NW-SEC-005 | Restricted files and safe durable mutation |
| NW-SEC-006 | Bounded untrusted input and KDF/resource metadata |
| NW-SEC-007 | Only selected profile reaches child process |
| NW-SEC-008 | Safe import and explicit reveal boundaries |
| NW-SEC-009 | Dependency, build and artifact supply-chain trust |
| NW-SEC-010 | Fail-safe errors and preservation of valid vault |

Every material change records applicable IDs in the run brief and traces them through plan, implementation, audit and verification.

## 5. Defensive implementation requirements

### Cryptography
Inspect exact crate APIs and versions. Check random source errors, key length, salt/nonce lengths, associated-data encoding, tag verification and algorithm identifiers. Never accept attacker-controlled KDF cost parameters.

### File handling
Use explicit path policy, restrictive creation permissions, same-directory temporary encrypted bytes, exclusive mutation locking, durable flush/sync and platform-tested replacement. Consider symlink/path races and stale temporary files. A failed operation must not destroy the old valid vault.

### Secret lifecycle
Find every plaintext conversion, clone, formatting path, error, tracing field, panic hook, process argument and environment mutation. Keep exposure scope narrow. Do not claim zeroization clears OS/compiler/runtime copies.

### CLI boundaries
Passphrases and values must not be command arguments. Hidden prompt or controlled stdin only. Lists show identifiers, not values. Explicit reveal is a separate output boundary. Warnings/errors never include secret values.

### Process invocation
Use direct OS process APIs; no shell interpolation. Inject only the chosen profile. Never print the final environment. Explain inherited environment and descendant exposure.

### Input parsing
Enforce byte-size and entry limits before allocation. Reject unsupported encodings, duplicate names and ambiguous grammar. Import must be all-or-nothing.

## 6. Scanner model

Use applicable layers:
- Cargo dependency/advisory and license/source checks;
- secret scanning for repository and required history;
- Rust SAST;
- parser fuzzing/property tests;
- filesystem/process integration tests;
- artifact integrity/provenance checks at release.

Do not claim coverage of a surface that does not exist. Record N/A only with a reason. A tool failure, unavailable credential, skip or stale run is NOT EVIDENCED.

## 7. Negative testing

For each control, construct the cheapest meaningful failure:
- wrong key and modified ciphertext;
- altered AAD and unknown KDF identifier;
- huge/invalid envelope rejected before KDF;
- secret canary absent from list/errors/Debug;
- concurrent writers do not lose updates;
- failed replacement leaves old vault readable;
- malformed import leaves vault unchanged;
- selected-profile child cannot see another profile's values;
- metacharacters are passed as argv data rather than shell code;
- scanner policy fails on a deliberately introduced test finding where safely feasible.

The test must exercise real crypto, real filesystem or real child process where that is the boundary. Pure domain tests can use deterministic seams, but not as a substitute for these integration tests.

## 8. Evidence and triage

Record revision, test command, tool/version/config, environment, result, finding ID, severity, root cause, control mapping, remediation and residual risk. Use synthetic canaries only.

Classify findings Critical, High, Medium or Low by exploitability, privilege, asset, impact and exposure. Critical/High block release unless a specifically authorized governance process accepts the risk; an agent cannot approve its own exception.

## 9. No-go conditions

Stop or block the affected operation/release if:
- crypto authority or algorithm metadata is ambiguous;
- untrusted metadata can cause unbounded KDF/resource use;
- tamper/wrong-key failure returns plaintext;
- passphrases or values leak through argv/output/errors/logs;
- a failed write destroys the previous vault;
- a security regression is skipped or fake-only;
- required scanner did not run;
- a Critical/High issue remains unresolved;
- evidence is not tied to candidate revision.

## 10. Conduct

Inspect actual code and tests first. Preserve controls. Prefer small, reviewable boundaries. Report uncertainty. Never fabricate scanner output, suppress findings for green CI, or call a security design complete without executable proof.
