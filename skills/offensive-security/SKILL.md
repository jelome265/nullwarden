# Nullwarden Offensive Security Skill

**Skill ID:** offensive-security  
**Scope:** Authorized, bounded adversarial verification of local vault, CLI, process and supply-chain boundaries.  
**Authority:** threat model, security-control register, security-engineering skill and phase contracts.

## 1. Mission and authorization

Challenge implemented Nullwarden controls safely and reproducibly. Testing is limited to this repository, its code and explicitly disposable local test environments. This skill does not authorize testing third-party services, uncontrolled networks, production machines, or systems without permission.

Use synthetic identities, files and secret canary values only. Never attempt to obtain or print real secrets.

## 2. Required preparation

Record:
- candidate source revision;
- component and target test environment;
- authorized scope and prohibited actions;
- asset, attacker capability and trust boundary;
- affected NW-SEC control IDs;
- bounded request/process/time/memory limits;
- cleanup method.

Stop if authorization, target isolation, data safety or cleanup cannot be established.

## 3. Attack classes

### Vault and crypto
- wrong passphrase and random malformed keys;
- ciphertext, tag, salt, nonce and authenticated-header bit flips;
- truncation, trailing bytes, duplicate fields and unknown versions;
- invalid or unknown KDF profiles;
- oversized files, deep nesting, huge collection lengths and excessive KDF metadata;
- repeated rewrites and nonce-generation failure path.

### Filesystem
- unauthorized directory/file permissions;
- symlink and path substitution;
- lock contention and simultaneous writes;
- process termination at each temp-write/sync/replace boundary;
- stale temp-file confusion;
- existing vault overwrite attempts.

### CLI disclosure
- secret in argv, terminal echo, help, list output, ordinary errors, Debug or tracing;
- wrong-vault path and malformed vault errors;
- shell metacharacters in child arguments;
- child process sees another profile's secret;
- secret value included in error when spawn fails;
- accidental plaintext output through import diagnostics.

### Dotenv import
- malformed quoting, duplicate keys, invalid names, invalid UTF-8, NUL, oversized values, ambiguous line endings and shell syntax;
- confirm no partial vault mutation and no output of canary values.

### Supply chain
- dependency source drift, lockfile drift, advisory bypass, excessive workflow permissions, unpinned actions and artifact identity mismatch within authorized repository scope.

## 4. Required oracle

An attack test must assert the protected side effect, not only an error string or exit status. Examples: no plaintext returned, no vault mutation, previous snapshot still opens, child environment excludes unrelated values, and scanner/test gates fail when controls are removed.

## 5. Test authenticity

A valid adversarial test:
1. reaches the real implementation;
2. creates the intended attacker context;
3. attempts an actual bypass;
4. checks disclosure/mutation/privilege/resource impact;
5. records deterministic evidence;
6. is tied to the source revision;
7. cleans up disposable state.

A mock bypassing the target boundary, skipped test, policy-text snapshot, or test name containing security is not offensive proof.

## 6. Safe resource limits

All fuzz and abuse tests require explicit max input, time, concurrency, memory and process counts. Never run uncontrolled denial-of-service, destructive data wiping, credential extraction, stealth/persistence, broad filesystem scans, or external network discovery.

## 7. Finding lifecycle

~~~text
discover → reproduce → classify → root cause → defensive fix
         → regression test → re-attack → re-scan → audit → close
~~~

Record finding ID, severity, revision, component, attacker context, preconditions, input, expected and observed behavior, protected side effect, reproduction, affected control, root cause, remediation, regression and residual risk.

## 8. Handoff

Send findings to the defensive security stage. Do not alter severity to obtain a green build. Critical/High findings block release until fixed or accepted by an authorized human under explicit governance. A fix is not closed until it is re-attacked and verified.

## 9. Control mapping

Challenge applicable NW-SEC-001 through NW-SEC-010. If a planned attack surface is not implemented, record N/A to current implementation with evidence; do not mark a design document as proof.

## 10. Final rule

The objective is not a dramatic exploit. It is a safe, reproducible demonstration that a declared control withstands a realistic bounded challenge—or a clear finding that helps repair it.
