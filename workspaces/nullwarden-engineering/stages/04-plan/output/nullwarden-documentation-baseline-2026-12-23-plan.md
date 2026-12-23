# Plan — documentation baseline and ICM

**Run ID:** nullwarden-documentation-baseline-2026-12-23  
**Target:** Phase 00 — Governance and documentation baseline

## Ordered work

1. Inspect Nullwarden and Sitolo repository structures, stages, skills, authority and license.
2. Create root authority and README.
3. Write product, scope, glossary and open-decision documents.
4. Write architecture, data model, vault-format and security contracts.
5. Establish engineering, test, error, dependency and NFR standards.
6. Implement nine-stage ICM with shared contexts, stage contexts, outputs and templates.
7. Adapt security/offensive/review skills and add context-loading skill.
8. Create phases 00–08 with prerequisites, deliverables, controls, tests, exit evidence and deferred scope.
9. Add System Map with all unimplemented objects marked ghost.
10. Implement a standard-library checker and unit tests.
11. Inspect GitHub tree, required paths, relative references and proposal status.
12. Record each stage, audit findings, remediation and exact verification state.

## Requirement boundaries

Do not implement Rust Core/CLI in the docs-first task. Do not add server/cloud. Do not turn recommended CLI features, crypto algorithms or persistence into user-approved requirements without a decision.

## Security mapping

Documentation touches NW-SEC-001 through NW-SEC-010. These remain design requirements, not runtime-verified controls.

## Acceptance evidence

Required root/docs/stage/phase/skill/map paths exist; product requirements and proposals are separated; checker tests pass; remote path inventory has no missing required entries; known path defects are fixed; independent audit/cold-agent/full-checker limitations remain explicit.
