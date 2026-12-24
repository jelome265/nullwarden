# Nullwarden

Nullwarden is a zero-knowledge secrets manager for securely storing and managing environment variables, API keys, credentials, and sensitive application configuration. Built with Rust, it keeps your secrets encrypted and under your control, locally.

**V1 is local-only.** Nullwarden consists of two deliverables:

- **Nullwarden Core** — the Rust library that owns the vault domain, cryptographic operations, encrypted file format, persistence boundary, and secret lifecycle.
- **Nullwarden CLI** — the terminal application that exposes the core through explicit, safe-by-default commands and developer workflows.

There is no Nullwarden server, cloud service, account system, hosted API, remote synchronization, or mandatory network dependency in v1. Future hosted capabilities are outside the v1 contract and require separate product and security decisions.

## Product boundary

Nullwarden manages application and developer secrets. It is not a consumer password manager, identity provider, general-purpose credential autofill product, or cloud secrets platform.

Its confirmed v1 purpose is local encrypted management of environment variables, API keys, credentials, and sensitive application configuration. A named-profile model, explicit reveal workflow, and child-process delivery are candidate capabilities tracked in [open decisions](docs/product/open-decisions.md); they are not all settled requirements.

## Security model

The phrase **zero-knowledge** is used narrowly: no Nullwarden-operated remote service exists in v1 or receives the vault, passphrase, derived key, or plaintext secrets. The local application must decrypt secrets to use them. Therefore, local malware, a compromised operating-system account, privileged process inspection, keyloggers, memory acquisition, or an intentionally invoked child process may still expose plaintext.

Encryption does not make a compromised host trustworthy. See the [threat model](docs/security/threat-model.md) and [cryptography and key management contract](docs/security/cryptography-and-key-management.md) before making security claims.

## Start here

1. [Product definition and v1 scope](docs/product/v1-scope.md)
2. [System architecture](docs/architecture/system-architecture.md)
3. [Threat model](docs/security/threat-model.md)
4. [Cryptography and key management](docs/security/cryptography-and-key-management.md)
5. [V1 delivery plan](v1/README.md)
6. [Documentation authority and ICM](docs/governance/documentation-authority.md)

## Repository structure

```text
Cargo.toml                 Rust workspace root
apps/nullwarden-cli/       CLI application (Phase 01 help-only skeleton)
crates/nullwarden-core/    Core library (Phase 01 skeleton)
docs/                      Canonical product, architecture and engineering contracts
v1/                        Ordered v1 phase plans and evidence
workspaces/                ICM workflow and stage-specific context
skills/                    Reusable engineering and security skills
map/                       System nouns, processes and change-impact routes
```

The Rust workspace currently contains only a help/version CLI skeleton and an empty Core foundation. Planned product behavior is not evidence that it exists.

## Engineering principles

- Rust is the implementation language for both deliverables.
- Keep the core independent of terminal presentation and command parsing.
- Use reviewed cryptographic constructions and maintained libraries; never invent cryptography.
- Keep plaintext in memory only for the shortest practical period and make secret exposure explicit.
- Never log, debug-print, telemetry-export, or include plaintext secrets in errors.
- Validate vault format versions and all resource-affecting metadata before expensive work.
- Make vault writes crash-safe and preserve the previous valid vault if a write fails.
- Use bounded inputs, deterministic error semantics, explicit ownership, and reproducible tests.
- Treat CI, tests, scanners, and documentation checks as evidence; none substitutes for the others.
- Do not add cloud, team, synchronization, remote API, or unrelated password-manager features to v1.

## Status

**Current state: Phase 01 implementation candidate.** The two-package Rust workspace, Core skeleton, and help-only CLI are present. No vault lifecycle, cryptographic runtime, file format, persistence, or secret operations are implemented. GitHub Actions runs the Rust build/test/lint matrix, dependency policy checks, secret scanning, and Rust SAST. The OS runner matrix is compatibility smoke evidence, not a product platform-support declaration.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md), the root [CLAUDE.md](CLAUDE.md), and the ICM workspace router before changing the repository. Security-sensitive changes must follow the security control register, threat model, defensive security skill, and applicable ICM stages.

## Security reports

Do not report a vulnerability by publishing secret material, a real vault, or a live credential. Follow [SECURITY.md](SECURITY.md) and use synthetic test material in reproducible reports.
