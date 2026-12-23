# Investigation — Nullwarden documentation baseline

**Run ID:** nullwarden-documentation-baseline-2026-12-23  
**Reference:** jelome265/sitolo, main

## Baseline

- Nullwarden had no Core/CLI source, Cargo workspace, executable or CI workflow.
- Existing MIT LICENSE was present and preserved.
- There was no established Nullwarden agent or engineering authority corpus.
- Sitolo has a nine-stage engineering ICM with explicit handoffs.
- Sitolo has security-engineering, offensive-security and engineering-review skills; these were adapted for Nullwarden.
- Sitolo shared context routes cover governance, technical, security, business, commercial, integration and phase subjects. Nullwarden versions were adapted without copying Sitolo's SME/commercial content.
- Sitolo System Map uses object/process/effect cards and live/leftover/ghost states; Nullwarden cards are ghost pending implementation.

## User-specified vs unspecified

Confirmed: product name, Core + CLI, Rust, local-only v1, managing environment variables/API keys/credentials/application config, docs-first with detailed ICM and plans.

Not specified: profiles, exact CLI commands, reveal, dotenv import, child execution, file format, KDF/cipher, recovery, platforms, CLI library and resource limits. These are proposed/open decisions.

## Trust boundaries

Encryption at rest does not protect an endpoint already controlled by an attacker. Local usage decrypts values. Environment variables can be inherited/inspected and are not confidential IPC. Bounded parsing, safe KDF handling, authenticated metadata, fresh nonces and crash-safe persistence need runtime negative tests.

## Conclusion

This task can establish documents, ICM and roadmap. It cannot establish implementation, performance, portability or cryptographic correctness without executable code.
