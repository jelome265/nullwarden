# Nullwarden Engineering Workspace

This workspace owns technical delivery of the local-only Nullwarden v1: Core, CLI, security, build, tests, documentation and release engineering.

## Inputs and authority

- Root policy: ../../CLAUDE.md
- Canonical docs: ../../docs/README.md
- Product boundary: ../../docs/product/v1-scope.md
- Security controls: ../../docs/security/security-control-register.md
- Phase plans: ../../v1/README.md
- Skills: ../../skills/

Use only the applicable exact documents. A router is a navigation aid, not an authority.

## Pipeline

01-select → 02-research → 03-investigate → 04-plan → 05-implement → 06-audit → 07-remediate → 08-verify → 09-deliver

This is an enforced state machine, not a checklist. Read [ENFORCEMENT.md](ENFORCEMENT.md) and use `scripts/ci/icm_run.py` to initialize and complete every stage. The CLI rejects invalid transitions and missing/malformed reports. CI validates hashes, handoffs and candidate revisions; the PR review gate requires the Stage 06 auditor to approve the exact final PR head. A report or commit alone is not approval.

Research always records an evidence decision. Every implementation-changing run receives an independent audit. Remediation is an explicit decision. If implementation changes during remediation, return to Stage 06 before Stage 08. A no-remediation result may proceed to verification.

## Security gate

Stage 01 records security relevance and selects NW-SEC control IDs. If relevant, carry IDs through the plan, implementation report, audit, remediation and verification. Security relevance includes cryptography, passphrases, secret values, CLI input/output, file parsing, filesystem writes, process execution, dependencies, CI and release artifacts.

## Stage routing

| Task | Destination |
|---|---|
| Start a run | stages/01-select/CONTEXT.md |
| Continue an open run | Current stage CONTEXT.md named by last handoff |
| Re-audit a remediation | stages/06-audit/CONTEXT.md |
| Review findings | stages/06-audit/output/ |
| Inspect phase evidence | ../../v1/[phase]/output/ |
| Change impact | ../../map/CLAUDE.md |

## Cross-cutting responsibilities

Product scope and command behavior are governed by docs/product/. Security requirements are governed by docs/security/. Architecture and file format are governed by docs/architecture/ and accepted ADRs. External cryptographic and dependency claims must be researched against current primary sources. Any unapproved proposal stays explicitly proposed.

## Do not load

Do not load unrelated phase plans, historical run outputs, full skills unrelated to the task, or all of docs/README.md's child corpus. Follow the active stage Inputs table.
