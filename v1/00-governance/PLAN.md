# Phase 00 — Governance and documentation baseline

**Status:** Planned  
**Goal:** Establish the source-of-truth corpus and an executable ICM workflow before product code is written.

## Scope

- Root authority and navigation (CLAUDE.md, AGENTS.md, CONTEXT.md).
- Canonical documentation index and authority rules.
- Product definition, v1 scope and glossary.
- System architecture, data model, vault-file contract and ADR baseline.
- Threat model, cryptography contract, security control register and CLI disclosure contract.
- Engineering standards, testing and supply-chain contracts.
- Nine ICM engineering stages and shared context routers.
- Defensive security, offensive security, and independent engineering-review skills.
- V1 phases 00–08 with prerequisites and exit conditions.
- Map schema and initial domain/process/effect map.
- Mechanical reference and ICM structure validation.

## Work breakdown

### 00.1 Repository authority
Confirm root branch, license, repository settings and existing files. Preserve the existing MIT license unless the repository owner approves a change. Establish the canonical authority hierarchy and ensure all agent entry points route to CLAUDE.md rather than duplicating rules.

### 00.2 Product and architecture corpus
Review the product boundary and v1 non-goals. Ensure every canonical subject has one owner. Explicitly state local-only, Core/CLI responsibilities, endpoint limitations, no password recovery, no rollback protection, and no FIPS claim.

### 00.3 ICM workflow
Implement the workspace router, engineering workspace, shared context routers, stages 01–09, output directories and stage reference contracts. Define human checks as human actions. Define stage revisit semantics: implementation changes after audit require a new audit before verification.

### 00.4 Engineering skills
Adapt security engineering, offensive security and engineering review skills to a local secrets manager. Preserve control IDs NW-SEC-001 through NW-SEC-010. Require real boundary testing and synthetic credentials.

### 00.5 V1 phase plans
Create detailed phase contracts from repository foundation to release. All phases start as PLANNED. Include explicit phase prerequisites, deliverables, controls, test/evidence matrix, exit criteria and deferred work.

### 00.6 Documentation integrity
Check relative links, references, required stage paths and phase path consistency. Run the checker on the exact candidate tree. Semantic correctness remains an independent human/audit task.

## Non-goals

No Core/CLI executable implementation, dependency selection, vault format serialization code, CI deployment, or release packaging is part of this phase. Those belong to later phases.

## Exit criteria

- Canonical docs index covers every accepted contract.
- Root and workspace routing resolve deterministically.
- Nine stage contexts and output directories exist.
- Required skills are present and Nullwarden-specific.
- All eight implementation phase plans exist.
- Reference/ICM checker executes and fails on deliberately missing required paths in tests.
- No false implementation or human-approval claims.
- Stage 06 audit and Stage 08 verification evidence identify the exact commit.
