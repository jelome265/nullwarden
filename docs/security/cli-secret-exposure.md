# CLI secret exposure contract

## 1. Purpose

A local secrets manager necessarily turns ciphertext into plaintext at use time. This document governs how Nullwarden obtains, displays, and supplies that plaintext so that accidental copies are minimized.

## 2. Input rules

- The master passphrase is read through a terminal prompt with echo disabled.
- Secret values are read through a hidden prompt or a documented standard-input mode.
- Neither passphrase nor secret value is accepted as a normal positional/flag argument.
- No passphrase environment variable or plaintext config-file fallback is defined in v1.
- Non-interactive use without a deliberately supported input channel fails closed; it must not silently echo a password.
- Confirmation prompts must identify the action without displaying secret material.

Command arguments may be captured by shells, process listings, diagnostic tools, terminal history, and CI logs. The CLI must not make argv the normal secret transport.

## 3. Output rules

- Profile and secret list commands print identifiers only.
- Ordinary success messages never contain values.
- Error variants contain operation/path context but never the secret, passphrase, derived key, ciphertext-decoded plaintext, or serialized payload.
- Debug output for secret-bearing types is redacted.
- An explicit get/reveal command writes exactly the requested value to stdout; it does not add labels or send the value to stderr.
- Warnings and prompts are written to stderr.
- A reveal operation is intentionally a disclosure boundary; terminal scrollback, pipes, redirection, screenshots, and terminal recording are the user's responsibility.

## 4. Process injection rules

- A run command requires one explicit profile.
- Only the selected profile is added to the child process environment.
- Secret values must not be written to an intermediate plaintext file.
- The child process is intentionally authorized to read the injected values.
- The environment is inherited by descendant processes unless the operating system or child program changes it.
- Same-user and privileged processes may be able to inspect process state or environment.
- Parent environment variables remain inherited under the default process model; profile entries override matching names deterministically. The final behavior must be verified on each supported OS.
- The CLI must not print the final environment block.
- Child exit and error reporting must not include secret values.

## 5. Import rules

A dotenv import source is plaintext. The CLI must display the exact source path and destination profile before import; warn that the source remains plaintext and that import does not securely erase it; parse only the documented subset; reject duplicate keys and malformed entries rather than guessing; never execute shell syntax or interpolation; avoid printing parsed values in preview output; and apply the imported set atomically so malformed input cannot partially update the vault.

## 6. Prohibited behavior

- No verbose flag that prints secret-bearing structures.
- No trace span that records secret values or passphrases.
- No plaintext crash-report or telemetry upload.
- No automatic copy-to-clipboard reveal.
- No implicit dotenv export.
- No shell `eval` construction from secret values.
- No secret interpolation in command strings.
- No process launch through a shell by default; use OS process APIs with argument boundaries.
