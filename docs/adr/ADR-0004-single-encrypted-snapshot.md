# ADR-0004: Single encrypted vault snapshot

**Status:** Accepted  
**Date:** 2026-12-23  
**Decision owner:** Repository owner  
**Approval recorded:** Explicit repository-owner approval on 2026-12-23

## Context

V1 stores a small set of named application secrets grouped into profiles on one local machine. A database, append-only journal, sync protocol, or per-entry file store would add operational and consistency complexity without a current requirement.

## Decision

Store the complete vault payload as one authenticated encrypted snapshot. Each mutation decrypts, validates, changes the domain object, serializes, encrypts with a new nonce, and atomically replaces the file under an exclusive lock.

## Consequences

Positive: small persisted surface; all names and values are encrypted together; simple backup is a copy of ciphertext; one authenticated payload avoids partial per-entry updates.

Negative: every mutation rewrites the complete payload; concurrent writers require serialization; no built-in history or rollback detection; bounded maximum vault size is required.

## Rejected alternatives

A database, append-only journal, sync protocol, or per-entry file store is not justified for the current v1 requirements. Do not introduce one pre-emptively.

## Implementation and verification gates

Acceptance selects the storage model; it does not establish a correct implementation. Phase 03 must define and test bounded parsing, maximum sizes, exclusive locking, reload-after-lock behavior, fresh nonce generation, restrictive file permissions, same-directory temporary writes, flush/sync/atomic replacement, failure preservation, and platform-specific behavior. Rollback detection is not provided by this decision.

## Revisit triggers

Measured vault size, write frequency, contention, or recovery requirements may justify a different storage model. Any change requires a new decision and compatibility/security analysis.
