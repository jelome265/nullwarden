# Phase context — Cryptographic substrate

**Status:** Planned. This phase has not been implemented or verified by the existence of this plan.

## Inputs
Argon2id/AEAD library selection, bounded profile, random salt/nonce, secret memory wrappers.

Load this phase's PLAN.md, the canonical documents named by that plan, and the relevant ICM stage artifacts only. Do not load every phase's corpus.

## Outputs
Crypto wrappers, known-answer vectors, negative tests, benchmarks, dependency review and updated ADR if approved.

## Required evidence
Current research, exact crates/features, vectors, wrong-key/tamper/AAD tests, benchmark data and scanner results.

## Workflow
Execute work through ICM stages 01–09. Record exact revisions. A changed implementation after audit requires re-audit. Update phase status only after Stage 08 evidence and the required human review.
