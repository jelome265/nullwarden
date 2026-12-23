# ADR-0004: Single encrypted vault snapshot

**Status:** Proposed — requires review during Phase 03  
**Date:** 2026-12-23  
**Decision owner:** Repository owner (approval pending)

## Context

V1 stores a small set of named application secrets grouped into profiles on one local machine. A database, append-only journal, sync protocol, or per-entry file store would add operational and consistency complexity without a current requirement.

## Proposed decision

Store the complete vault payload as one authenticated encrypted snapshot. Each mutation decrypts, validates, changes the domain object, serializes, encrypts with a new nonce, and atomically replaces the file under an exclusive lock.

## Consequences

Positive: small persisted surface; all names and values are encrypted together; simple backup is a copy of ciphertext; one authenticated payload avoids partial per-entry updates.

Negative: every mutation rewrites the complete payload; concurrent writers require serialization; no built-in history or rollback detection; bounded maximum vault size is required.

## Revisit triggers

Measured vault size, write frequency, contention, or recovery requirements may justify a different storage model. Do not replace the snapshot with SQLite or a journal pre-emptively.
