# Phase context — Vault format and persistence

**Status:** Planned. This phase has not been implemented or verified by the existence of this plan.

## Inputs
Versioned envelope, strict parser, limits, lock, encrypted snapshot, atomic replacement.

Load this phase's PLAN.md, the canonical documents named by that plan, and the relevant ICM stage artifacts only. Do not load every phase's corpus.

## Outputs
Codec, encrypted repository, file permission and lock strategy, failure-injection tests.

## Required evidence
Tamper/malformed/oversized tests, KDF gate ordering, concurrent writer, permission and crash/failure evidence.

## Workflow
Execute work through ICM stages 01–09. Record exact revisions. A changed implementation after audit requires re-audit. Update phase status only after Stage 08 evidence and the required human review.
