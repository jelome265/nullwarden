# Technical context router

| Subject | Source | What it governs |
|---|---|---|
| System boundaries | docs/architecture/system-architecture.md | Core/CLI topology and responsibilities |
| Domain data | docs/architecture/data-model.md | Vault/profile/secret invariants |
| Persisted format | docs/architecture/vault-file-format.md | Envelope, authentication and compatibility |
| Rust quality | docs/engineering/rust-engineering-standard.md | Language and lint requirements |
| Failure semantics | docs/engineering/error-and-logging.md | Error/output restrictions |
| Testing | docs/engineering/testing-strategy.md | Evidence authenticity and gates |
| Dependency policy | docs/engineering/dependency-and-supply-chain.md | Crates, CI and artifacts |

Do not create a new crate, storage backend, process abstraction or plugin system until an actual requirement and measurable benefit exist. Re-check the implementation before describing the current state.
