# Phase 00 — Governance and documentation baseline

**Status:** IN PROGRESS  
**Goal:** Establish the source-of-truth corpus and an executable ICM workflow before product code is written.

## Scope

- Root authority and navigation.
- Canonical product, architecture, security and engineering documents.
- Threat model, cryptographic proposal, security control register and CLI disclosure contract.
- Nine ICM stages, shared context routers and stage outputs.
- Nullwarden-specific defensive security, offensive security, engineering review and context-loading skills.
- V1 phases 00–08 with prerequisites, deliverables and exit evidence.
- System Map schema and object/process/effect routes.
- Mechanical Markdown-reference and ICM structure validation.

## Work breakdown

1. Inspect current repository, license and existing branch state; preserve existing MIT license.
2. Establish one root authority and routing hierarchy.
3. Separate explicit user requirements from recommendations and open decisions.
4. Define product, architecture, data-model, vault-format and security contracts.
5. Establish the nine-stage ICM and exact handoff artifacts.
6. Adapt relevant Sitolo skills and shared context; do not copy unrelated SME/commercial assumptions.
7. Produce phase contracts with prerequisites, controls, tests, exit criteria and deferred work.
8. Add map cards; mark all non-implemented objects and flows ghost.
9. Implement documentation integrity checker and tests.
10. Inspect remote tree, required paths, relative links and decision statuses.
11. Record all ICM stages and unresolved verification gates.

## Non-goals

No Rust Core/CLI product implementation, cryptographic dependency selection, vault-format serialization, product CI/build workflow or release packaging. A narrowly scoped documentation-only integrity workflow is included to execute the Phase 00 checker on clean GitHub runners; it does not build or release product code.

## Current progress

Canonical docs, ICM scaffold, skills, phase plans, System Map, checker and run reports are present. Five checker unit tests passed in an isolated local checkout; a remote tree inventory found all 114 required paths. Three relative map links and document decision-status ambiguities were corrected.

Remaining: full checker execution from a clean full checkout, a fresh-agent cold-start task, independent semantic audit, remediation/re-audit and final verification. Phase 00 is not complete.

## Exit criteria

- Canonical index and root/workspace routing are complete.
- Nine stage contexts/templates/output folders exist.
- Skills and all eight implementation-phase plans exist.
- Checker detects missing required paths and invalid local references.
- No false implementation or human-approval claims exist.
- Fresh agent completes a bounded cold-start task using routed context.
- Independent audit of docs/ICM is recorded and all required remediation re-audited.
- Stage 08 verifies the exact candidate revision.
