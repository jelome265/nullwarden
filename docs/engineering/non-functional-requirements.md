# Nullwarden non-functional requirements

**Status:** V1 target requirements and measurement plan. Numeric budgets remain open until benchmark and platform evidence exists.

## 1. Security and privacy

- Secret values are encrypted at rest. If the optional profile model is accepted, profile names and secret names must also remain inside the encrypted payload.
- A copied vault does not reveal plaintext without a successful offline passphrase guess.
- All vault ciphertext and authenticated header metadata are integrity-protected.
- Untrusted metadata cannot select arbitrary KDF resource parameters.
- Passphrases and secret values are absent from command arguments, default output, diagnostics and logs.
- Runtime use requires no Nullwarden-operated server, network, account, telemetry or update check.
- Same-user/privileged process inspection is a residual risk; child-process environment exposure is additionally conditional on accepting NW-DEC-003.

## 2. Data integrity and durability

- Mutations are all-or-nothing.
- A failure before durable replacement preserves the previous valid vault.
- Writers serialize mutations and reload after lock acquisition.
- Temporary data is encrypted before it is written to disk.
- Unsupported file versions fail explicitly; no silent downgrade.
- Migration or passphrase change never destroys source data before a verified replacement exists.
- Directory/file synchronization behavior is tested on every supported OS/filesystem class.

## 3. Performance

Argon2id is intentionally memory-hard. Its exact profile and acceptable unlock latency must be measured on declared supported hardware. Do not invent a latency threshold before baseline measurements.

Record:
- CPU model and core count;
- physical and available memory;
- OS and filesystem;
- Rust toolchain, build mode and crate versions;
- Argon2 memory, passes and lanes;
- median and tail unlock latency;
- peak memory and contention behavior.

Set a user-experience budget and safe memory ceiling from measured results before release. A slow benchmark is not solved by silently lowering KDF cost without security review.

If the single-snapshot model in NW-DEC-008 is accepted, measure open/decrypt/serialize/encrypt/write latency at representative vault sizes. Use measurements to set limits. Do not introduce a database or journal pre-emptively.

## 4. Resource bounds

Define and test explicit maximums for:
- envelope file bytes;
- decrypted payload bytes;
- number of profiles;
- secrets per profile and total;
- profile and secret name bytes;
- secret value bytes;
- dotenv file bytes, line bytes and entries if import is approved;
- KDF profile memory and time;
- fuzz input size, run time and process count.

Reject over-limit inputs before unbounded allocation or expensive derivation. Limits must be documented and justified with tests/benchmarks.

## 5. Portability

A platform is supported only after the relevant CLI, terminal, permission and locking tests pass on that platform. Child-process tests are also required if NW-DEC-003 is accepted. Do not equate compilation with operational support.

The default vault path and directory/file permissions must follow platform conventions, and an explicit path override must remain available for testing and advanced users.

## 6. Reliability and failure semantics

- Use typed errors with no sensitive payload.
- No silent fallback when crypto metadata, file replacement or required sync fails.
- A corrupted vault is reported, not overwritten or automatically repaired.
- Interrupted mutations leave a valid old vault or a clearly recoverable state that never masquerades as a successful write.
- A locked vault must not be read-modify-written without the same concurrency protocol.
- Child process spawn failures do not disclose injected environment values.

## 7. Maintainability

- Two v1 packages only: Core and CLI.
- Keep public Core APIs small and domain-driven.
- Add abstractions only for a real boundary, repeated behavior or testable platform seam.
- Maintain one canonical document per requirement subject.
- Phase plans, map cards and ICM routers reference canonical sources instead of copying them.
- Strict compiler/Clippy/lint and dependency policy are enforced in CI after Phase 01.

## 8. Observability

V1 has no remote telemetry. Diagnostics are local and deliberately sparse. If local logs are later introduced, they must be opt-in or clearly documented, redact values by construction, have bounded retention, and never contain passphrases, derived keys, ciphertext-decoded payloads or complete child environments.

## 9. Accessibility and usability

- Help text describes disclosure behavior and limitations.
- Destructive overwrite/delete operations are explicit.
- Hidden input failure in a non-interactive context fails closed.
- Errors provide a safe next step without exposing sensitive input.
- The user is warned that loss of the master passphrase may be unrecoverable if NW-DEC-006 is accepted.

## 10. Release claim discipline

A requirement is not verified by a design document. V1 release claims require the exact revision, executed tests, platform matrix, scanner evidence, artifact integrity and human approval described in Phase 08.
