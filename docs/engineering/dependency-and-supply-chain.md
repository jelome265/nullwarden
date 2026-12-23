# Dependency and supply-chain policy

## 1. Dependency posture

Every runtime dependency increases the attack surface, maintenance burden, build graph, and license obligations. Add a dependency only when it materially reduces implementation risk or complexity.

Cryptographic code must come from maintained, reviewed libraries. Do not implement primitives manually. The selected crates must be evaluated for maintainer activity, release history, advisory status, license, unsafe surface, transitive dependency graph, feature flags, and Rust toolchain compatibility.

## 2. Required controls

- Commit Cargo.lock for all executable/workspace packages.
- Pin the Rust toolchain used by CI and release builds.
- Run cargo check, tests, formatting and strict Clippy in CI.
- Run cargo audit or an equivalent RustSec advisory check.
- Run cargo deny or equivalent license, source, and advisory policy.
- Run secret scanning on tracked content and history where configured.
- Run Rust SAST on the candidate revision.
- Pin third-party GitHub Actions to immutable commit SHAs, with readable comments for versions.
- Grant CI the minimum repository/token permissions needed.
- Do not expose signing or publishing secrets to untrusted pull-request code.
- Produce an attributable release artifact with checksum and provenance/attestation where supported.

## 3. Dependency exception

An advisory or policy exception requires a record containing package, version, advisory/control, affected path, exploitability review, reason, mitigation, owner, expiry/review date, and authorized approval. A broad allow rule or silent suppression is prohibited.

## 4. Reproducibility

A release must identify source revision, toolchain version, lockfile digest, build workflow and run, target triple, build features, artifact digest, scanner results, and signing/provenance state.

A local successful build is not production release evidence.
