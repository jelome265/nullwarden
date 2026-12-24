# Contributing to Nullwarden

## 1. Before starting

Read CLAUDE.md, docs/README.md, the v1 scope, and the applicable ICM workspace/stage context. Select the smallest bounded task and identify the phase contract it advances. Do not start implementation from a phase title alone.

## 2. Scope

V1 is limited to Nullwarden Core and Nullwarden CLI on the local machine. A change that adds a server, cloud, sync, team sharing, account management, GUI, daemon, plugin platform, or general password-manager capability is outside the current scope and requires an explicit product decision.

## 3. Change workflow

Use the nine ICM stages and the executable state machine described in [ENFORCEMENT.md](workspaces/nullwarden-engineering/ENFORCEMENT.md): initialize a run with `scripts/ci/icm_run.py init`, complete each stage with `scripts/ci/icm_run.py complete`, and validate the final manifest before delivery. Do not hand-edit state or skip a transition.

01 Select → 02 Research → 03 Investigate → 04 Plan → 05 Implement → 06 Audit → 07 Remediate → 08 Verify → 09 Deliver.

The research stage always records whether external evidence is required. Any implementation-changing run receives an independent semantic audit. Remediation is an explicit decision stage. If remediation changes implementation, re-audit before verification. CI does not replace human review or semantic audit.

## 4. Coding requirements

- Rust first; keep Core independent from the CLI.
- Prefer standard, reviewed libraries and small abstractions.
- Validate all untrusted inputs at the boundary.
- Keep errors typed and non-sensitive.
- Never print or log secret values or passphrases.
- Never pass secrets in argv.
- Add positive and negative tests for security-sensitive behavior.
- Use real filesystem/crypto/process boundaries in integration tests.
- Do not use real secrets or customer credentials in fixtures.
- Preserve the prior vault on failed writes, imports, or migrations.
- Follow docs/engineering/rust-engineering-standard.md.

## 5. Git and review

Use focused commits with factual messages. Never force-push or rewrite history. The repository owner may authorize direct pushes to main for a specific task. Such permission does not grant blanket future merge/release authority. Never represent an agent's own check as a human approval.

Before delivery, inspect the full diff, identify changed contracts and controls, state what ran, and list unverified areas.

## 6. Documentation

Update the canonical document when behavior or an invariant changes. Add an ADR for consequential architecture changes. Update routers and indexes when files move. Keep phase output evidence separate from canonical contracts. A new document must have a single clear owner and must not duplicate another source of truth.

## 7. Security reports

Use synthetic canaries. Do not publish live secrets, real vault files, passphrases, tokens, private keys, or sensitive filesystem dumps. Follow SECURITY.md for vulnerability reporting.
