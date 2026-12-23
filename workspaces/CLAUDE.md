# Nullwarden workspace router

The workspace layer selects a bounded owner for an organizational task. It does not define product behavior or technical architecture.

## Workspace selection

| Work domain | Workspace | Primary responsibility |
|---|---|---|
| Product and engineering | nullwarden-engineering/ | Product contract refinement, Rust architecture, implementation, security, tests, CI, release and technical documentation |

Nullwarden v1 is a small two-component local product maintained through one integrated engineering workspace. Do not create additional organizational workspaces for hypothetical departments. Security and product decisions remain distinct authorities in docs/, but their execution is routed through the same engineering ICM because there is no separate team or delivery organization.

## Selection rule

Choose the workspace from the primary decision that must be made, not from file extension, programming language or repository surface. Record cross-cutting dependencies in the run brief. If product scope or security-risk approval requires the repository owner, state that human decision explicitly; an agent cannot create that approval.

## Loading

Read this router, then the selected workspace CLAUDE.md and CONTEXT.md, then the active stage context. Do not load all sibling stages or the complete documentation corpus for every run.

## Authority

This router is navigation only. Canonical decisions remain in docs/ and accepted ADRs. v1/ contains proposed/approved phase plans and is not implementation evidence.
