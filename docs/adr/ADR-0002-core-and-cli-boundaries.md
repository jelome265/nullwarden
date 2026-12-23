# ADR-0002: Two-component Core and CLI architecture

**Status:** Accepted  
**Date:** 2026-12-23  
**Decision owner:** Repository owner

## Context

Cryptography, vault format, persistence, validation, and domain operations need tests independent of terminal parsing and process execution. At the same time, the v1 product has only one user-facing executable.

## Decision

The Rust workspace has exactly two deliverables:
- nullwarden-core: reusable library containing domain, use cases, cryptography, format, and local persistence;
- nullwarden-cli: binary containing argument parsing, prompts, output policy, and platform path resolution. Direct child-process execution is a separate optional capability governed by NW-DEC-003.

No separate daemon, server, UI, SDK workspace, plugin runtime, or generic adapter framework is part of v1.

## Consequences

Core tests can exercise real crypto and filesystem behavior without CLI noise. CLI tests cover terminal input, process arguments, stdout/stderr and safe output. Child-process environment tests apply only if NW-DEC-003 is accepted. Public Core APIs remain private until a real second consumer exists.

## Revisit triggers

A second real client, stable external library consumers, or a well-evidenced platform adapter need may justify additional crates. The existence of a possible future consumer is not sufficient.
