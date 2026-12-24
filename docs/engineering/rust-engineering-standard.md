# Rust engineering standard

## 1. Workspace and language policy

- Rust is the implementation language for Core and CLI.
- Use the current stable Rust toolchain selected during Phase 01; pin it in the repository and update through a reviewed change.
- Phase 01 pins Rust 1.100.1 in rust-toolchain.toml, using Rust 2024 and Cargo resolver 3.
- Do not declare an MSRV until dependency and target-platform constraints are validated; the pinned workspace toolchain is not an MSRV claim.
- Keep Core and CLI as the only v1 workspace packages.
- Do not introduce unsafe Rust. Any later exception requires a written safety case, isolated module, justification, and independent review; the default policy is forbid unsafe code.

## 2. Correctness and error handling

- Use typed errors with stable categories and actionable non-sensitive context.
- Propagate errors; do not use unwrap, expect, panic, todo, unimplemented, or unreachable in production paths.
- Avoid silent fallbacks and implicit defaulting for security metadata.
- Parse and validate external data at boundaries; use validated domain types internally.
- Keep mutation APIs narrow and encode invariants in constructors or private fields.
- Prefer explicit state transitions over boolean flags.
- Do not use lossy conversion for secret values or vault bytes.
- Do not ignore I/O flush, sync, lock, rename, or permission errors.

## 3. Secret-specific code rules

- Secret-bearing types must redact Debug and must not derive ordinary output traits casually.
- Avoid cloning secret values. When a clone is unavoidable, document the ownership/lifetime reason.
- Use a reviewed secret wrapper and zeroization mechanism where appropriate; understand that best-effort zeroization is not a proof against every memory copy.
- Never use secrets in error strings, assertion messages, tracing fields, or test failure output.
- Tests use synthetic canary values only.
- Do not place realistic credentials in fixtures or examples.
- Use closures or narrow exposure APIs when passing plaintext to a required boundary.

## 4. API and module design

- Core must be independent of CLI libraries and process execution.
- Avoid public API expansion until a real caller exists.
- Keep modules cohesive: domain, crypto, envelope/format, persistence, and use cases.
- Avoid generic plugin systems, trait hierarchies, and abstraction layers without two real implementations or a tested seam.
- Public Core APIs document invariants and failure cases.

## 5. Lints and CI quality

The workspace should enforce strict Rust compiler and Clippy warnings. The initial policy denies at least:
- unwrap_used and expect_used;
- unwrap_in_result and expect_fun_call;
- panic, todo, unimplemented, unreachable, and debug macros;
- unsafe code;
- missing public API documentation where appropriate;
- ignored must-use results.

Clippy configuration must be checked against the pinned toolchain so that every deny rule exists. CI must not bypass checks with global allow attributes, blanket warning suppression, or continue-on-error.

## 6. Formatting and documentation

- rustfmt is mandatory.
- Public API docs describe invariants and failure cases.
- Comments explain why, not merely restate code.
- No emoji in source, docs, commit messages, or user-facing CLI output.
- Examples must use synthetic values and must not teach plaintext argv or insecure export workflows.
