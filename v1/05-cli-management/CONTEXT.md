# Phase context — CLI management commands

**Status:** Planned. This phase has not been implemented or verified by the existence of this plan.

## Inputs
Hidden inputs, explicit unlock, profile/secret commands, safe output and stable errors.

Load this phase's PLAN.md, the canonical documents named by that plan, and the relevant ICM stage artifacts only. Do not load every phase's corpus.

## Outputs
CLI command tree and real-binary integration tests.

## Required evidence
Prompt no-echo, argv inspection, canary stdout/stderr, no overwrite, error and exit behavior.

## Workflow
Execute work through ICM stages 01–09. Record exact revisions. A changed implementation after audit requires re-audit. Update phase status only after Stage 08 evidence and the required human review.
