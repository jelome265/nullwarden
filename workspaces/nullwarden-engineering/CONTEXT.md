# Nullwarden Engineering Pipeline Context

**Mode:** Engineering ICM  
**Owner:** Nullwarden repository owner for product/architecture/risk approval; engineering contributors for implementation and evidence.

## Inputs

| Source | Location | Scope | Purpose |
|---|---|---|---|
| Root authority | ../../CLAUDE.md | Full file | Repository constraints |
| Documentation index | ../../docs/README.md | Routing sections | Canonical sources |
| Current phase plan | ../../v1/[phase]/PLAN.md | Active phase | Bounded deliverable |
| Security register | ../../docs/security/security-control-register.md | Applicable controls | Control identity |
| Context-loading rules | shared/context-loading.md | Full file | Loading discipline |
| ICM enforcement | ENFORCEMENT.md | Full file | State transitions, evidence contract and GitHub integration gates |

## Pipeline

01-select → 02-research → 03-investigate → 04-plan → 05-implement → 06-audit → 07-remediate → 08-verify → 09-deliver

A stage does one job and emits a named artifact. The next stage consumes that exact path. Do not infer a replacement when an input is missing. Initialize and complete every stage through scripts/ci/icm_run.py; the manifest is the machine-validated transition ledger.

## Security applicability

Mark security_relevant yes when a change may affect secret confidentiality, integrity, key derivation, encryption, vault parsing, file permissions, mutations, imports, command execution, output channels, dependency/build trust, or release artifacts. An uncertain boundary is treated as relevant until investigation proves otherwise.

## Working artifacts

Every run uses a stable run slug and stores output in each stage's output directory. At minimum:
- 01-select: run brief;
- 02-research: research memo or explicit no-external-research decision;
- 03-investigate: current-state findings;
- 04-plan: implementation contract;
- 05-implement: implementation report;
- 06-audit: independent audit matrix and findings;
- 07-remediate: finding disposition and correction report;
- 08-verify: exact command/evidence report;
- 09-deliver: handoff and integration summary.

## Revisit rules

- Scope change after research: revise Stage 01, then re-run affected stages.
- Plan change after investigation: revise Stage 04.
- Material implementation change after audit: return to Stage 06.
- Failed verification: return to Stage 07, then audit again if code changes, then verify.
- New security evidence may reopen a previously closed control.
- Human approval is a human action and must never be inferred from file presence or CI state.

## Status semantics

An output folder containing only .gitkeep is PENDING. A report file indicates an artifact exists, not that the claim is correct or approved. Stage status is determined by the report's explicit disposition and evidence, not folder presence.
