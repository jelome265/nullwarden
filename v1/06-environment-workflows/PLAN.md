# Phase 06 — Environment workflows

**Status:** Planned  
**Goal:** Support a narrow, deterministic dotenv import and run a selected command with one selected profile.

## Preconditions

- Phase 05 safe CLI input/output is verified.
- NW-DEC-003 (process run) and/or NW-DEC-004 (dotenv import) has been explicitly accepted. Implement only the approved sub-workflow; if both are declined, do not create an empty or speculative phase implementation.
- CLI secret disclosure contract is reviewed.
- Supported OS process APIs and environment behavior have been investigated.

## Scope

- Explicit dotenv import from a caller-selected file;
- a strict documented v1 dotenv grammar;
- atomic import into one profile;
- child-process run with exactly one selected profile;
- safe argument passing without a shell.

## Work breakdown

### Dotenv parser/import

1. Specify accepted syntax, encoding, line endings, comments, whitespace, quoting and escape behavior before implementation.
2. Explicitly reject variable expansion, command substitution, shell execution, backticks, source, multiline shell continuation and ambiguous duplicate keys.
3. Reject malformed lines and duplicate identifiers; do not silently skip or partially import.
4. Bound file size, line length, entry count, key length and value length.
5. Parse into secret-aware temporary structures; do not print values in previews or errors.
6. Show source path and destination profile, warn that source is plaintext and will not be securely erased, then require confirmation.
7. Apply the entire import as one Core mutation. If any line fails, vault state remains unchanged.

### Child-process run

1. Require an explicit profile selection and a command after an unambiguous argument separator.
2. Use the OS process API directly; do not invoke a shell or construct shell source from secret data.
3. Resolve only the selected profile and apply deterministic environment override semantics.
4. Preserve caller-defined command arguments without reinterpretation.
5. Do not print or log the resulting environment.
6. Inherit child stdout/stderr by default; report spawn/exit errors without environment content.
7. Document that the target and its descendants receive the secrets and that the parent environment is inherited.
8. Verify exact environment contents using a harmless test child on each supported OS.

## Security controls

Primary: NW-SEC-004, NW-SEC-007, NW-SEC-008, NW-SEC-010; NW-SEC-003 also applies.

## Required evidence

- parser grammar and bounded resource contract;
- table-driven tests for valid, invalid, duplicate, malformed and adversarial dotenv inputs;
- proof invalid imports do not mutate vault;
- canary output and error redaction tests;
- child process receives selected profile only, with correct override and no cross-profile values;
- hostile shell metacharacters are passed as data and are not executed;
- cross-platform process environment and exit behavior evidence.

## Exit criteria

Import is explicit, deterministic, bounded, and atomic. Run injects only selected profile data without plaintext intermediary file, shell evaluation, argv secrets, or environment output. Limitations of inherited process environments are documented.

## Deferred

No automatic file discovery, repository scanning, shell integration, direnv replacement, IDE plugin, CI injection or cloud secret provider.
