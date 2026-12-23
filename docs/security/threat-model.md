# Proposed v1 threat model

**Status:** Target threat model for the local-only product boundary. The exact file-storage and child-process surfaces depend on acceptance of NW-DEC-008 and NW-DEC-003.

**Security boundary:** one local operating-system user, one CLI process, and a candidate encrypted vault file.  
**V1 objective:** protect vault contents at rest from an attacker who obtains a copy of the encrypted file but does not already control the unlocked endpoint.

## 1. Assets

| Asset | Security property | Primary protection |
|---|---|---|
| Secret values | Confidentiality and integrity | KDF + AEAD; minimal plaintext lifetime |
| Profile/secret names | Confidentiality | Stored inside encrypted payload |
| Master passphrase | Confidentiality | Hidden prompt; never persisted or logged |
| Derived encryption key | Confidentiality | Narrow lifetime; guarded memory; zeroization best effort |
| Vault file | Integrity and availability | AEAD, bounded parser, atomic write, mutation lock |
| Optional child process (NW-DEC-003) | Correct scoped secret delivery | Explicit profile selection and deterministic environment policy, if accepted |
| Build and release artifacts | Integrity and provenance | Locked dependencies and CI/release evidence |

## 2. Adversaries

- **Offline file thief:** obtains a copy of the encrypted vault but not the passphrase or unlocked process.
- **Local unprivileged attacker:** runs as another OS user and attempts to read the vault or temporary files.
- **Same-user malicious process:** runs with the same user permissions and attempts to inspect files, process environments, terminal output, or memory.
- **Privileged host attacker:** has administrator/root/kernel-level control.
- **Malicious or corrupted vault input:** supplies malformed, oversized, tampered, truncated, or unsupported vault bytes.
- **Supply-chain attacker:** compromises a dependency, build workflow, toolchain, or release artifact.
- **Accidental operator disclosure:** a user places a secret in history, command arguments, logs, a terminal transcript, or an unintended child process.

## 3. Trust boundaries

1. Terminal input to the CLI.
2. CLI to Core function arguments.
3. Untrusted vault bytes to the envelope parser.
4. Passphrase to KDF and derived key to AEAD.
5. Core plaintext payload to the CLI process.
6. CLI to the child process environment.
7. Repository source/dependency/toolchain to the built artifact.
8. Local filesystem permissions, replacement semantics, and temporary-file handling.

Every boundary must define valid input, size limits, failure behavior, and the secret exposure consequences.

## 4. Security goals

- A copied vault file does not reveal secret values without a successful passphrase guess.
- Wrong passphrases, altered ciphertext, or altered authenticated metadata fail without partial plaintext release.
- Resource-affecting metadata cannot select unbounded KDF work or allocation.
- Plaintext values are not emitted by normal diagnostics or list commands.
- The CLI does not require secret values or passphrases in process arguments.
- If NW-DEC-003 is accepted, a child process receives only the selected profile's values.
- Failed writes do not corrupt the last valid vault.
- Dependency and build changes are attributable and reviewed.

## 5. Threat scenarios and required controls

| ID | Scenario | Required behavior |
|---|---|---|
| T-01 | Attacker copies vault file | Offline guessing is made expensive by the selected approved password KDF; ciphertext remains authenticated |
| T-02 | Attacker changes salt, nonce, algorithm, or ciphertext | Header validation or AEAD authentication rejects the vault |
| T-03 | Attacker crafts huge KDF parameters | Unknown profile is rejected before KDF allocation |
| T-04 | Attacker supplies oversized/deep malformed file | Bounded parser rejects before unbounded allocation |
| T-05 | Wrong passphrase | Uniform unlock failure; no partial plaintext |
| T-06 | CLI prints secret in debug/error output | Redaction tests and typed errors prevent disclosure |
| T-07 | User supplies secret as an argv value | CLI interface provides prompt/stdin path and does not define plaintext argv support |
| T-08 | Child receives unrelated profiles | If NW-DEC-003 is accepted, run injects only one selected profile |
| T-09 | Two writers mutate at once | Exclusive lock and reload-after-lock prevent lost updates |
| T-10 | Process crashes during replacement | Temporary write and atomic replacement preserve prior valid state |
| T-11 | Dependency/workflow compromised | Dependency policy, scanners, locked builds, narrow CI permissions and release attribution |
| T-12 | Same-user malware inspects process | Explicitly residual; v1 does not claim same-user isolation |

## 6. Out-of-scope threats and limitations

V1 cannot reliably protect against a compromised kernel, root/administrator, or OS account already controlling the process; keyloggers, screen capture, clipboard capture, memory dumps, debugger attachment, or swap/hibernation capture; a malicious child process that is intentionally given secret values; a weak or reused passphrase vulnerable to offline guessing; malicious source code or a compromised binary; secrets already exposed before import or copied to other systems; filesystem rollback to a prior valid snapshot; forensic recovery of previously written plaintext or encrypted snapshots; or denial of service through deletion of the vault or damage to the host filesystem.

These are documented limitations, not accepted implementation defects. The product must not imply otherwise.

## 7. Assumptions

- The user controls the host and understands which process receives a profile.
- The operating system CSPRNG is trustworthy.
- The passphrase is sufficiently strong and not shared with another service.
- The supported filesystem provides the replacement semantics validated by the platform test suite.
- The user protects backups and local account access.
- The user does not treat profiles as access-control boundaries against other local processes.

## 8. Security residual risk

The largest residual risk is plaintext handling on an endpoint that must ultimately use the values. Encryption at rest cannot eliminate exposure once a value is decrypted. The product's job is to reduce unnecessary copies and unintended disclosure, not to promise that the process environment is an isolated secret channel.

## 9. Review triggers

Revisit this threat model when adding import/export formats, passphrase recovery, OS keychain integration, daemonization, persistent sessions, sync, cloud, multi-user access, remote APIs, new file types, plugins, or process execution features.
