# Product definition

**Product:** Nullwarden  
**Category:** Local-first application secrets manager  
**Implementation language:** Rust  
**V1 deliverables:** Nullwarden Core and Nullwarden CLI  
**V1 operating model:** local machine, encrypted vault file, no hosted service

## 1. Product statement

Nullwarden is a zero-knowledge secrets manager for securely storing and managing environment variables, API keys, credentials, and sensitive application configuration. Built with Rust, it keeps secrets encrypted and under the user's control, locally.

The working product hypothesis is that developers need a deliberately controlled local encrypted store instead of scattering application secrets across plaintext environment files, project configuration, notes, and copied deployment snippets. A repeatable process-delivery workflow may be useful, but it remains optional pending NW-DEC-003.

## 2. Primary user and job

Working hypothesis: the primary v1 user is a developer or technical operator who manages secrets for local application development, testing, and other explicitly local command workflows. Validate this user/job assumption before treating it as a market fact.

A proposed core job-to-be-done is to:

1. create a vault protected by a strong passphrase;
2. create named profiles that represent a project or deployment context;
3. store and update named secret values;
4. inspect profile and secret names without exposing values;
5. deliberately retrieve a value when necessary;
6. run a program with the selected profile's values in its process environment;
7. import an existing simple dotenv file into the encrypted vault.

V1 does not assume an organization, team, server, account, or centralized administrator.

## 3. Value proposition

- Encrypted local persistence replaces a plaintext file as the primary managed store.
- The vault is usable without a Nullwarden account or network connection.
- The Core/CLI boundary allows the cryptographic and domain logic to be tested independently of terminal behavior.
- Profiles reduce accidental cross-project injection by limiting the values supplied to a child process.
- Safe defaults reduce disclosure through terminal output, command arguments, logs, and accidental exports.

## 4. Product meaning of zero-knowledge

In v1, zero-knowledge is a constrained product claim, not a claim that the local machine cannot observe plaintext.

There is no Nullwarden-operated server or cloud service that receives or decrypts the vault. When a vault operation is invoked, a local process must derive the encryption key from the user's passphrase and decrypt the data needed for that operation. If NW-DEC-003 is accepted, the selected values are also supplied to a child process. The operating system, a privileged attacker, malware, a keylogger, memory inspection, and any process deliberately given plaintext remain within the local trust boundary.

Use the more technically precise phrases **local-only** and **client-side encrypted** in architecture and security explanations. Marketing wording must never imply protection from a compromised endpoint.

## 5. Product success measures

V1 success is measured by working behavior and security evidence, not feature count:

- a new user can initialize a vault and store a secret without placing the secret in command history;
- a vault can be closed and reopened with the correct passphrase;
- an incorrect passphrase and tampered vault fail closed;
- secret values are never shown by list operations or ordinary diagnostics;
- if NW-DEC-003 is accepted, selected values can be supplied to a child process without writing a plaintext dotenv file;
- vault updates survive normal process termination and documented crash-injection tests without destroying the previous valid vault;
- the supported operating systems pass the same core correctness and security test matrix;
- the release artifact is reproducible enough to attribute it to a source revision and CI evidence.

## 6. Product principles

- Local data ownership is the default.
- No network is required for normal v1 operation.
- The smallest useful domain model is preferred over a generic credential platform.
- Secret names and values are separate concepts; names are not secret values.
- Listing metadata must not reveal values.
- Decryption is explicit and short-lived.
- If process delivery is accepted, a child process receives only the selected profile, not every profile.
- Data loss is a security and reliability defect.
- No recovery mechanism may quietly weaken the encryption boundary.
- Security claims must be tied to a threat model and executed evidence.

## 7. Explicit non-goals

V1 is not:

- a consumer password manager or browser autofill tool;
- a hosted secrets API, cloud vault, SaaS control plane, or synchronization service;
- a team-sharing, multi-user, role-based-access, or approval platform;
- a secrets broker, daemon, sidecar, or background agent;
- an automated cloud-provider rotation platform;
- an environment deployment platform or CI secret store;
- an SSH agent, certificate authority, identity provider, or key management service;
- an encrypted file-sync client;
- a general-purpose encrypted document store.

These may be assessed after v1 using evidence and a separate architecture review. They are not implied commitments.
