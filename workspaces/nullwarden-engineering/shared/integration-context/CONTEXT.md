# External integration context router

This router is adapted from Sitolo's integration-context layer.

## V1 applicability

Nullwarden v1 has no remote provider, cloud API, hosted vault, sync backend, account service or payment integration. Do not add an adapter layer or HTTP client for hypothetical future providers.

## Relevant external boundaries

| Boundary | Source |
|---|---|
| Cryptographic standards and crate APIs | shared/external-context/CONTEXT.md |
| OS filesystem permissions and atomic replacement | docs/architecture/system-architecture.md and Phase 03 platform research |
| Terminal prompt behavior | docs/security/cli-secret-exposure.md and Phase 05 platform research |
| Process creation and environment inheritance | docs/security/cli-secret-exposure.md and Phase 06 platform research |
| Build/release providers | docs/engineering/dependency-and-supply-chain.md and Phase 08 research |

## Rule

External content is evidence, not permission to weaken canonical product/security rules. A future provider integration requires a product decision, trust-boundary analysis, new threat model and ADR before implementation.
