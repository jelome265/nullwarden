# Run brief — Nullwarden documentation baseline

**Run ID:** nullwarden-documentation-baseline-2026-12-23  
**Date:** 2026-12-23  
**Repository:** jelome265/nullwarden, main  
**Classification:** bootstrap, documentation, governance, architecture and security engineering  
**Target phase:** v1 Phase 00  
**Security relevance:** yes; all NW-SEC-001 through NW-SEC-010 considered.

## Explicit user requirements

| ID | Requirement |
|---|---|
| R-01 | Product name Nullwarden |
| R-02 | V1 consists of Nullwarden Core and Nullwarden CLI |
| R-03 | Rust |
| R-04 | Local-only v1; server/cloud deferred |
| R-05 | Manage env variables, API keys, credentials and sensitive application configuration |
| R-06 | Documentation-first, detailed ICM, phase plans, skills and engineering context |

## Scope and exclusions

In scope: root authority, canonical contracts, open decisions, nine-stage ICM, shared context routers, adapted skills, nine phase plans, System Map, checker/tests and execution evidence. Excluded: Core/CLI runtime implementation in this documentation-first task; cloud/server; unapproved design expansion.

## Unconfirmed proposals

Profiles, exact CRUD, reveal, dotenv import, child-process injection, recovery semantics, UTF-8 values, encrypted snapshot file, KDF/cipher and supported platforms. These are tracked in docs/product/open-decisions.md, not user-approved.

## Success conditions

Required paths exist; confirmed requirements are distinct from proposals; security controls/evidence semantics are explicit; checker tests pass; structure/reference evidence is reported honestly; all stages have output artifacts; unresolved findings remain visible.

## Human decisions outstanding

Owner decision is still needed on proposed CLI capabilities, import/run workflows, recovery, cryptographic construction/KDF profile, persistence model and supported platforms.
