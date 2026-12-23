# ADR-0001: Local-only v1

**Status:** Accepted  
**Date:** 2026-12-23  
**Decision owner:** Repository owner

## Context

The product definition identifies local encrypted storage as the v1 value proposition. A hosted service, account system, synchronization layer, or cloud control plane would introduce remote trust, operations, authentication, availability, and key-distribution requirements before the local secrets workflow is proven.

## Decision

V1 is a local application consisting of Nullwarden Core and Nullwarden CLI. Vault content remains in a user-controlled local encrypted file. Normal runtime use has no Nullwarden server, cloud service, network call, or remote account requirement.

## Consequences

Positive: smaller trust boundary and operational surface; offline operation; no hosted service has access to the vault; core and CLI can be validated without cloud infrastructure.

Negative: no synchronization or multi-device continuity; no team sharing or centralized recovery; user owns backups and local access control; endpoint compromise remains in scope as a residual risk.

## Rejected alternatives

A cloud-hosted vault, managed API, or sync service is rejected for v1. It may be reconsidered only through a separate post-v1 decision and threat model.

## Revisit triggers

Evidence of a validated multi-device or team requirement, a user-owned remote storage model, or a clearly justified business need may trigger a new architecture decision. None is a v1 commitment.
