# ADR-0002: Two-component Core and CLI architecture

**Status:** Accepted  
**Date:** 2026-12-23  
**Decision owner:** Repository owner

## Context

Cryptography, vault format, persistence, validation, and domain operations need tests independent of terminal parsing and process execution. At the same time, the v1 product has only one user-facing executable.

## Decision

The Rust workspace has exactly two deliverables:
- nullwarden-core: reusable library containing domain, use cases, cryptography, format, and local persistence;
- nullwarden-cli: binary containing argument parsing, prompts, output policy, platform path resolution, and child-process execution.

No separate daemon, server, UI, SDK workspace, plugin runtime, or generic adapter framework is part of v1.

## Consequences

Core tests can exercise real crypto and filesystem behavior without CLI noise. CLI tests cover terminal, process arguments, stdout/stderr, and child-process environment. Public Core APIs remain private until a real second consumer exists.

## Revisit triggers

A second real client, stable external library consumers, or a well-evidenced platform adapter need may justify additional crates. The existence of a possible future consumer is not sufficient.
