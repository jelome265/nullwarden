# Phase 01 — Rust workspace and delivery foundation

**Status:** ACTIVE  
**Goal:** Establish a small, reproducible Rust workspace and trustworthy CI without implementing product behavior prematurely.

## Preconditions

- Phase 00 has an owner-authorized transition to Phase 01. Its independent semantic audit and fresh-agent cold-start exceptions remain open and are not treated as passed.
- Current stable Rust release, edition/resolver, target operating systems, dependency policy and MSRV are investigated in this phase before pinning.
- ADR-0002 and docs/engineering/rust-engineering-standard.md are the applicable architecture/engineering authorities; confirm their current acceptance status before implementation.

## Scope

Create only:
- Cargo.toml workspace root;
- crates/nullwarden-core;
- apps/nullwarden-cli;
- pinned rust-toolchain.toml;
- rustfmt.toml, Clippy policy and Cargo configuration only when needed;
- .github/workflows for formatting, check, test, Clippy, dependency and secret policy;
- deny.toml and lockfile;
- minimal help executable and Core crate skeleton.

No business feature implementation beyond compile/test smoke paths.

## Work breakdown

1. Pin the latest published stable Rust release, use Rust 2024 and Cargo resolver 3, and declare MSRV only after dependency and target compatibility is validated. Phase 01's OS runner matrix is compile/test compatibility evidence only, not a declaration of supported product platforms.
2. Create the two-package workspace. Core must not depend on CLI or terminal/process crates.
3. Define library and binary package metadata, license files and package exclusions.
4. Configure strict compiler and Clippy policy; verify every lint exists on pinned stable.
5. Add deterministic formatting, check, test and Clippy workflow jobs.
6. Add Cargo dependency policy for licenses, sources and advisories. Avoid blanket exceptions.
7. Pin third-party GitHub Actions to immutable commit SHAs.
8. Set workflow permissions to least privilege; separate untrusted PR jobs from any future release signing.
9. Add secret scanning and an initial Rust SAST workflow, recording real results.
10. Add workspace smoke tests proving Core and CLI compile independently.
11. Record reproducible local commands and CI evidence.

## Security controls

NW-SEC-009 is primary. NW-SEC-003 and NW-SEC-004 apply to initial CLI boundary even before secret operations exist. Do not add secret-bearing test fixtures.

## Required tests and evidence

- rustfmt --check;
- cargo check --workspace --all-targets;
- cargo test --workspace --all-targets;
- cargo clippy --workspace --all-targets with deny warnings and policy lints;
- cargo deny checks for advisories, licenses, bans/sources as configured;
- cargo audit or accepted equivalent;
- secret scanner and Rust SAST completed on candidate revision;
- CI permissions and action pinning reviewed;
- lockfile and toolchain identity recorded.

A scanner unavailable due to credentials or platform is NOT EVIDENCED, not pass.

## Exit criteria

A fresh checkout builds reproducibly on the declared toolchain. Both packages compile. Strict lint and baseline tests pass. Required CI jobs execute on main. No dependency or scanner exception is unreviewed. The workspace contains only the two intended packages.

## Deferred

Cryptographic runtime dependencies and algorithm implementations are Phase 02. Vault persistence and file format are Phase 03. No generic service framework, daemon or separate platform crate is permitted without new evidence.
