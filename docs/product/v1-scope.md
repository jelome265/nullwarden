# V1 product scope

**Status:** Boundary baseline; detailed command/capability set is proposed pending product confirmation  
**Release target:** A secure, usable local secrets workflow built from Nullwarden Core and Nullwarden CLI.

## 1. User-decided boundary and proposed capabilities

The user explicitly specified local-only v1, Rust, and two deliverables: Core and CLI. The detailed capabilities below are engineering recommendations to make the product useful; they are not all separately confirmed user requirements. Confirm consequential command/data-loss behavior before treating each as binding.

### Vault lifecycle

- Initialize one local encrypted vault at a user-selected or platform-default path.
- Unlock a vault for one CLI invocation.
- Reject unsupported format versions, malformed envelopes, invalid KDF profiles, and authentication failures.
- Preserve the prior valid file when a mutation cannot be completed safely.
- Support an explicit encrypted-file backup/restore workflow only if it can be implemented without plaintext export or unsafe overwrite semantics.

### Profiles

- Maintain named profiles inside the encrypted payload.
- Create, list, and delete profiles.
- Keep a built-in default profile.
- Require an explicit profile selection for process injection.
- Prevent deleting the last usable/default profile.

Profiles are organizational and selection boundaries; they are not OS security principals or permission boundaries.

### Secret operations

- Set or replace a secret in a named profile.
- Retrieve a value only through an explicit reveal operation.
- List names without values.
- Remove a named secret.
- Validate names against the documented portable environment-variable grammar.
- Accept secret input through a hidden prompt or standard input, never as a normal command-line argument.
- Keep empty values valid unless implementation tests establish a platform limitation.

### Developer workflows

- Import a deliberately selected dotenv file into a profile.
- Parse the documented v1 dotenv subset without shell execution, interpolation, command substitution, or network access.
- Run a caller-selected program with the selected profile's values in its environment.
- Return the child process exit status where representable.
- Keep child stdout/stderr connected to the caller unless the user explicitly redirects them.
- Do not create a plaintext file as an intermediate representation.

## 2. Candidate CLI surface (proposal)

The exact Clap syntax is finalized during the CLI phase, but the capability boundary is:

| Command family | Purpose | Secret disclosure |
|---|---|---|
| init | Create a new vault | No secret values printed |
| profile create/list/delete | Manage profile names | Names only |
| secret set | Add or replace a value | Value read from hidden prompt/stdin |
| secret list | List names for one profile | Values never printed |
| secret get | Explicitly reveal one value | Secret written to stdout by explicit request |
| secret remove | Delete one value | No secret values printed |
| env import | Import a supported dotenv file | Source file contains plaintext; warning and confirmation required |
| run | Execute a command with one profile injected | Child process intentionally receives selected values |

No passphrase flag, secret-value flag, debug dump, or implicit plaintext export is allowed. A command that reveals data must be explicit in its name and help text.

## 3. V1 exclusions

The following are out of scope:

- remote sync, server, cloud, login/account, web dashboard, browser extension;
- team vaults, invitations, sharing, multi-user authorization;
- cloud provider integrations or automated rotation;
- persistent unlocked sessions, background daemon, system tray, GUI;
- shell plugin ecosystem or IDE extensions;
- arbitrary file attachment storage;
- binary secrets and non-UTF-8 process environment values;
- general password-manager fields such as URLs, TOTP seeds, passkeys, and autofill rules;
- plaintext export as a standard workflow;
- automatic secret scanning of entire disks or repositories;
- claims of FIPS validation, Common Criteria certification, or independent security certification.

## 4. Proposed portability policy

The following rules are proposals associated with NW-DEC-007, NW-DEC-010 and NW-DEC-011. They become binding only after the product/data-model decisions are accepted and platform behavior is verified.

The proposed profile/secret model is portable across supported OS process environments:

- profile names use a bounded ASCII grammar and normalized case;
- secret names use uppercase ASCII environment identifiers: first character A-Z or underscore, remaining characters A-Z, digits, or underscore;
- secret values are UTF-8 strings and reject NUL;
- duplicate names are handled deterministically;
- environment-name comparisons follow the portable case-insensitive collision rule so Windows and Unix cannot silently interpret the same vault differently.

The implementation phase must test this contract on every supported OS before release. Any exception must be recorded as an explicit platform limitation.

## 5. Proposed acceptance boundary

V1 is not complete merely because CRUD works. It requires:

- encrypted-at-rest proof and tamper rejection;
- incorrect-passphrase rejection;
- validated KDF/cipher parameters and bounded vault parsing;
- safe secret input and no value leakage in logs/errors/listing;
- atomic and serialized vault mutations;
- selected-profile-only child-process injection;
- command/environment behavior tests on supported platforms;
- security negative tests and independent audit;
- reproducible release and documented recovery/loss limitations.

## 6. Scope change rule

A request for cloud, remote API, sync, sharing, team roles, or an additional product surface is a v1 scope change. It must not be added as a convenience subtask. Record the proposed user value, security impact, data ownership, operating cost, migration implications, and a separate post-v1 decision.
