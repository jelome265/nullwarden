# Phase 04 — Core domain and vault operations

**Status:** Planned  
**Goal:** Implement a small, invariant-preserving domain API on top of the verified encrypted repository.

## Preconditions

- Phase 03 format and persistence are verified.
- Core crypto and storage boundaries have real integration tests.
- The product owner has accepted the profile/secret model and identifier/value decisions.

## Scope

- Vault, Profile, SecretName and SecretValue domain types;
- portable identifier validation;
- profile and secret operations;
- optional batch mutation only if dotenv import (NW-DEC-004) is accepted; otherwise do not add a speculative import API;
- narrow API for CLI use.

## Work breakdown

1. Implement private-field validated types; prevent callers bypassing grammar with direct public constructors.
2. Implement the default profile invariant and profile uniqueness policy.
3. Implement profile create/list/delete; prevent deletion of the final/default profile.
4. Implement secret set/get/list/remove; list returns names only.
5. Make duplicate and replacement behavior explicit and deterministic.
6. Use non-Display/non-Debug secret value wrappers and explicit exposure methods.
7. Apply NUL, UTF-8, aggregate count and size limits consistently.
8. Ensure every mutation is one repository transaction: load latest, validate, mutate, encrypt, replace.
9. Ensure operations expose typed domain/storage errors without secret values.
10. Add property tests for uniqueness, normalization, deletion invariants and serialization roundtrip.
11. Prove operations work after process restart and do not depend on in-memory global state.

## Security controls

Primary: NW-SEC-001, NW-SEC-003, NW-SEC-004, NW-SEC-005, NW-SEC-006, NW-SEC-010.

## Required evidence

- Core API documentation and data-invariant matrix;
- positive/negative domain unit tests;
- persistence integration tests for each mutation;
- secret redaction assertions and canary output inspection;
- multi-operation and concurrent writer tests;
- failure behavior and no-partial-mutation evidence.

## Exit criteria

All v1 domain operations are available only through Core APIs and preserve invariants. Listing never returns values. Invalid names/data are rejected by Core, not merely by CLI. Mutations are durable or leave the prior vault unchanged.

## Deferred

Terminal input, prompts and command structure are Phase 05. Process environment and dotenv operations are Phase 06.
