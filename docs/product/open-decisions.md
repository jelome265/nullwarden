# Nullwarden V1 open product and architecture decisions

**Purpose:** distinguish the user's explicit requirements from engineering proposals that still need a decision.  
**Status:** Open decision register. The presence of a recommendation is not approval.

## 1. Confirmed product boundaries

These are directly specified by the repository owner:

| ID | Requirement | Status |
|---|---|---|
| NW-PROD-001 | Product name is Nullwarden | Confirmed |
| NW-PROD-002 | V1 has Nullwarden Core and Nullwarden CLI | Confirmed |
| NW-PROD-003 | Built with Rust | Confirmed |
| NW-PROD-004 | Local-only v1; no server/cloud capability in v1 | Confirmed |
| NW-PROD-005 | Purpose is managing environment variables, API keys, credentials and sensitive application configuration | Confirmed |
| NW-PROD-006 | Secrets are encrypted and remain under the user's local control | Confirmed |
| NW-PROD-007 | Documentation-first start, deeply detailed ICM, phase plans, engineering context and skills | Confirmed |

These requirements govern later proposals. A future cloud plan is not a v1 requirement.

## 2. Candidate capability decisions

The following are design recommendations, not independently confirmed feature requirements.

| ID | Decision | Current recommendation | Trade-off / reason | Decision state |
|---|---|---|---|---|
| NW-DEC-001 | Named profiles | Include a small profile concept if multiple project contexts are a core user workflow | Enables project separation and selected-profile run; adds naming/CRUD semantics and is not an OS security boundary | Proposed |
| NW-DEC-002 | Secret operations | Set, list names, remove and an explicit reveal command | CRUD gives minimum manageability; reveal intentionally discloses plaintext | Proposed |
| NW-DEC-003 | Run command | Provide an explicit command that supplies one selected profile to a child process | Avoids a plaintext export file; child and descendants receive values and may expose them | Proposed |
| NW-DEC-004 | Dotenv import | Treat as optional migration convenience; defer if it delays secure vault/core/CLI behavior | Importing plaintext safely requires a precise grammar, resource bounds and atomic semantics | Proposed; candidate for deferral |
| NW-DEC-005 | Passphrase prompt | Prompt per CLI invocation; no persistent daemon or unlocked session | Smaller exposure window and no session management; more prompts | Proposed |
| NW-DEC-006 | Recovery | No vendor recovery or escrow in v1 | Keeps the zero-knowledge/local boundary simple; passphrase loss means permanent loss | Proposed; high-impact |
| NW-DEC-007 | Secret value types | UTF-8 text only for v1 | Fits environment variables and portable process APIs; binary secrets deferred | Proposed |
| NW-DEC-008 | Vault storage | One encrypted snapshot file | Simple backup and atomic snapshot; each write rewrites full payload; rollback detection absent | Proposed; ADR-0004 pending |
| NW-DEC-009 | Cryptography | Argon2id + an AEAD construction selected after research | Protects copied vault files while balancing offline-guessing cost and local usability | Proposed; ADR-0003 pending |
| NW-DEC-010 | Supported platforms | Decide only after prompt, permissions, locking and atomic replacement behavior are proven | Avoid promising unsupported filesystem or terminal semantics | Open |
| NW-DEC-011 | Secret naming rules | Portable environment variable identifiers | Avoids platform case-collision and invalid process environment names | Proposed |
| NW-DEC-012 | Default vault path | OS convention with user override | Usability vs surprising file placement; exact OS support not yet selected | Open |

## 3. Recommended V1 priority

The minimum coherent vertical slice should prove:
1. create a local encrypted vault;
2. unlock with a passphrase;
3. set, list names and remove a secret;
4. retain no plaintext vault as the system of record;
5. reject wrong passphrase and tampering;
6. close/reopen and preserve data through failed writes;
7. use the selected secret safely in a real local developer workflow.

Profiles and child-process injection are strong candidates because they make environment secrets practically usable. Dotenv import is the most deferrable convenience capability: it should not delay a secure Core, safe CLI or durable persistence boundary.

Do not add secret history, audit events, clipboard, autotype, GUI, plugin framework, key rotation scheduler, cloud, sharing, team roles or a daemon without evidence of a v1 need.

## 4. Decision protocol

For every item:
- record the human decision and date;
- update this table;
- update the owning canonical contract;
- add or amend an ADR when architecture, crypto, compatibility or recovery semantics change;
- update phase acceptance and security controls;
- re-run the relevant ICM audit and verification.

A commit authored by an agent, phase plan, test, or existing wording does not count as approval by the repository owner.

## 5. Release-blocking unresolved decisions

Before implementing a persisted v1 vault format, NW-DEC-008 and NW-DEC-009 must be decided. Before declaring supported platforms, NW-DEC-010 and NW-DEC-012 must be evidenced. Before claiming a finished v1 workflow, confirm the final CLI capability set and whether dotenv import is included.
