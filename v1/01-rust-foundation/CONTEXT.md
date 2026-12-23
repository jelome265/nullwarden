# Phase context — Rust workspace foundation

**Status:** Planned. This phase has not been implemented or verified by the existence of this plan.

## Inputs
Two-package Cargo workspace, pinned toolchain, strict lints, dependency policy, CI.

Load this phase's PLAN.md, the canonical documents named by that plan, and the relevant ICM stage artifacts only. Do not load every phase's corpus.

## Outputs
Cargo workspace, Core/CLI skeleton, rust-toolchain, Cargo.lock, workflows and scanner configuration.

## Required evidence
Fresh-checkout build, check/test/Clippy/format gates, lockfile, pinned actions, workflow permissions and scans.

## Workflow
Execute work through ICM stages 01–09. Record exact revisions. A changed implementation after audit requires re-audit. Update phase status only after Stage 08 evidence and the required human review.
