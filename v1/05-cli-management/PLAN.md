# Phase 05 — CLI vault and secret management

**Status:** Planned  
**Goal:** Deliver explicit, safe-by-default terminal operations over Nullwarden Core.

## Preconditions

- Phase 04 Core API and tests are verified.
- A hidden/no-echo passphrase prompt implementation is selected and reviewed for supported terminals.
- The user-facing command contract is reviewed.

## Scope

- CLI help and command tree;
- vault init and per-invocation unlock;
- profile CRUD/list;
- secret set/list/get/remove;
- exit-code mapping and output policy;
- path resolution and permission handling.

## Work breakdown

1. Research and select a minimal argument parser only if it materially improves correctness/usability; define the final command grammar without adding unrelated configuration systems.
2. Resolve default vault path per supported OS using documented platform conventions and restrictive directory permissions.
3. Make every command accept an explicit alternative vault path for testing and advanced use.
4. Use hidden terminal input for passphrase and secret values. Use explicit stdin mode for scripted use; do not add plaintext value/passphrase flags.
5. Define non-interactive behavior. Never fall back to echoing secret input.
6. Initialize a vault without overwriting existing data silently.
7. Implement profile and secret command handlers using Core only.
8. Ensure list operations display names only.
9. Ensure explicit get writes exactly the requested value to stdout and metadata/warnings to stderr.
10. Map Core errors to stable non-sensitive CLI errors and exit codes.
11. Add process-level CLI tests capturing stdout/stderr and argv.
12. Add tests showing canary values do not appear in errors, list output, help, debug or tracing.

## Security controls

Primary: NW-SEC-003, NW-SEC-004, NW-SEC-005, NW-SEC-010.

## Required evidence

- help and command behavior snapshots with no real values;
- no-echo input tests on supported terminal environments;
- argv/process-inspection proving secrets are not command flags;
- stdout/stderr canary tests;
- no-overwrite and path permission tests;
- wrong passphrase, unsupported file and I/O failure behavior;
- integration tests executing the real binary.

## Exit criteria

A developer can initialize a vault, unlock per invocation, create/list/delete profiles, set/list/reveal/remove secrets using safe input and output paths. No persistent unlock daemon is introduced. List and ordinary errors never reveal values.

## Deferred

Dotenv import, run command and child environment manipulation are Phase 06.
