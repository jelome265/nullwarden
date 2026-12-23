# Phase context — Release and distribution

**Status:** Planned. This phase has not been implemented or verified by the existence of this plan.

## Inputs
Supported targets, attributable build, checksum/provenance, user docs and release approval.

Load this phase's PLAN.md, the canonical documents named by that plan, and the relevant ICM stage artifacts only. Do not load every phase's corpus.

## Outputs
Tagged binaries, checksums, build attestation where supported, release notes and archived evidence.

## Required evidence
Exact source/toolchain/lockfile, artifact digest, tests/scans, compatibility and human release approval.

## Workflow
Execute work through ICM stages 01–09. Record exact revisions. A changed implementation after audit requires re-audit. Update phase status only after Stage 08 evidence and the required human review.
