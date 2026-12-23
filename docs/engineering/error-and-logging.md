# Error handling and logging contract

## 1. Goals

Errors must tell the user what operation failed and what safe next step is available without disclosing passphrases, secret values, derived keys, or decrypted payloads.

V1 does not require remote telemetry or persistent application logs. The default CLI should be quiet and deterministic.

## 2. Error categories

Core errors should distinguish invalid identifier or domain operation; vault not found or already exists; unsupported format or KDF profile; malformed envelope or payload; authentication/decryption failure; cryptographic random-source failure; lock contention or lock failure; filesystem read/write/permission/sync/replace failure; resource limit exceeded; invariant violation; and internal unexpected failure.

The CLI maps these to stable, non-sensitive user messages and appropriate exit codes. Avoid exposing low-level cryptographic detail that creates an oracle beyond the documented distinction between unsupported data and unlock/authentication failure.

## 3. Secret redaction

- Error types must not contain secret values or passphrases.
- Debug formatting of secret wrappers must be redacted.
- Tracing spans, metrics, crash reports, panic hooks, test output, and diagnostics must not capture secret data.
- Do not include the full serialized vault or command environment in error context.
- File paths may reveal project names; avoid printing them where that creates unnecessary disclosure, and never use secret values as paths.

## 4. Output channels

- stdout is reserved for explicit machine-readable or explicitly revealed data.
- stderr is used for prompts, warnings, and human-readable diagnostics.
- List commands never write values to either stream.
- Child stdout/stderr behavior is inherited by default; Nullwarden does not inspect or redact output produced by an intentionally invoked child.
- Errors from the child process must not include the injected environment block.

## 5. Panic and crash posture

Production code must avoid panic-based control flow. A panic or abort can still leave memory artifacts or temporary files. Temporary files must be encrypted before writing and created with restrictive access. On restart, stale temporary artifacts are detected and handled without interpreting them as the authoritative vault.

Do not install panic hooks that dump environment variables, vault contents, or arbitrary secret-bearing structures.
