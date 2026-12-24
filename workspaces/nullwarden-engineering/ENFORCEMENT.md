# ICM state, provenance and integration enforcement

**Status:** Normative engineering workflow control.  
**State-machine implementation:** `scripts/ci/icm_run.py`.  
**Trusted PR review validation:** `scripts/ci/check_pr_review.py`.  
**Trusted event provenance:** `scripts/ci/create_stage_attestation.py` and `scripts/ci/check_stage_attestations.py`.  
**Trusted integration workflow:** `.github/workflows/icm-integration.yml`.  
**Untrusted candidate checks:** `.github/workflows/icm-candidate-ci.yml`.

## 1. Trust boundary

A pull request must not control the workflow, validator, tests or policy that decide whether that same pull request satisfies integration requirements.

The trusted integration workflow uses `pull_request_target` and is loaded from the protected default branch. It checks out the trusted revision into `trusted/`, checks out the pull-request revision into `candidate/` as data, and executes only trusted scripts from `trusted/`. It does not execute PR-controlled scripts, tests, build commands, package managers or dependencies. It publishes one GitHub Check Run named `ICM trusted / Integration gate` directly against the live PR head SHA; this is the exact check to require in the `main` ruleset.

Review-state changes are re-evaluated through the `issue_comment` event using the exact maintainer command `/icm recheck`. This event runs from the default branch. The trusted workflow verifies the commenter's authenticated GitHub account and write-level repository permission before starting validation. The `pull_request_review` event is intentionally not used for privileged validation because GitHub runs its workflow from the PR merge ref, which is controlled by the PR.

Because this repository is public, the repository owner must explicitly allow the `pull_request_target` event in GitHub Actions workflow execution protections. Scope the policy to this repository/trusted workflow and trusted actors; keep `issue_comment` limited to repository writers. Do not enable broad privileged workflow execution merely to make the gate run. An event blocked by policy leaves the required exact-head check absent, so integration remains blocked.

The separate `ICM candidate CI` workflow uses the ordinary `pull_request` event. It may execute PR-controlled tests and builds, but has read-only repository permissions, no secrets, and is not an authoritative integration gate. Do not make this workflow the source of required ICM enforcement checks.

The trusted gate checks the live pull-request metadata on every run. It rejects non-`main` targets, a changed base SHA, stale candidate checkout, missing evidence and invalid lifecycle state.
Fork pull requests are supported through the base repository's `refs/pull/<number>/head` ref. Fork content is treated as untrusted data only; no workflow, test, build command, package manager or dependency from the fork is executed by the trusted gate.

**Bootstrap limitation:** PR #1 introduces these workflows and validators, so the trusted workflows do not exist on `main` until PR #1 is integrated. A workflow added by PR #1 cannot make itself a trusted base-branch control for PR #1. The first integration is therefore a manually controlled bootstrap decision: obtain a genuinely independent review, verify the exact candidate and its tests, and configure the `main` ruleset before accepting subsequent PRs. Do not execute PR-controlled validators in a privileged bootstrap workflow. After this initial installation, subsequent PRs are evaluated by the trusted base-branch workflow.

## 2. State machine

Normal progression:

`01-select → 02-research → 03-investigate → 04-plan → 05-implement → 06-audit → 07-remediate → 08-verify → 09-deliver`

Controlled remediation loops:

- Stage 07 with `implementation_changed: true` requires a new candidate SHA and returns to Stage 06.
- Stage 07 with `implementation_changed: false` preserves the candidate SHA and proceeds to Stage 08.
- Stage 08 with `result: fail` returns to Stage 07.
- Stage 08 with `result: pass` proceeds to Stage 09.
- Stage 09 marks the run `ready_for_integration`; it does not approve or merge a pull request.

The validator rejects skipped or out-of-order stages, missing/invalid reports, changed report hashes, incomplete handoffs, self-audit, unapproved candidate drift, remediation that skips re-audit and incomplete final runs. The nine-stage lifecycle remains unchanged.

## 3. Initialize and complete a run

Every engineering pull request targeting `main` must carry exactly one machine-readable run manifest:

`workspaces/nullwarden-engineering/runs/<run-id>/run.json`.

Initialize before Stage 01:

```sh
python3 scripts/ci/icm_run.py init \\
  --run-id <lowercase-run-slug> \\
  --actor-login <declared-executor-login> \\
  --security-relevant yes
```

New runs set `provenance_required: true`. Do not hand-edit the manifest. Complete transitions only through `icm_run.py complete`. The `actor_login` and `executor_kind` fields are declared executor attribution; they are not authenticated actor identity.

For every stage:

1. Create the stage report under its existing output directory.
2. Commit the report to the PR branch.
3. In GitHub Actions, manually run **ICM stage attestation** using the `main` branch. The workflow must exist on the default branch; GitHub requires write access to run a `workflow_dispatch` workflow. Supply the PR number, ICM run ID, next event sequence, stage, committed artifact path and candidate SHA for Stages 05–09.
4. Confirm the attestation workflow completes successfully. Record its workflow run ID.
5. Complete the stage locally, supplying the attestation run ID:

```sh
python3 scripts/ci/icm_run.py complete \\
  --manifest workspaces/nullwarden-engineering/runs/<run-id>/run.json \\
  --stage 01-select \\
  --artifact workspaces/nullwarden-engineering/stages/01-select/output/<run-id>-brief.md \\
  --actor-login <declared-executor-login> \\
  --executor-kind agent \\
  --attestation-run-id <github-actions-run-id>
```

The trusted workflow authenticates the actual GitHub Actions event actor using `GITHUB_ACTOR` and `GITHUB_ACTOR_ID`, confirms the account is a human GitHub User with write-level repository permission, and records its stable account ID, login, permission, workflow reference, event, run ID and attempt. GitHub requires repository write access to dispatch the workflow; the trusted job also queries the collaborator permission endpoint. The attestation is stored as a GitHub Actions artifact for 90 days. Expired or unavailable artifacts block integration; do not replace missing evidence with a manually written actor claim.

Commit the updated manifest after completing the transition. Every manifest commit after genesis must append exactly one event; prior events and immutable run metadata cannot be rewritten. The report must already exist with the recorded digest in the manifest transition's tree. A later edit to a recorded report makes validation fail.

## 4. Candidate revision protocol

1. Complete Stages 01–04 and their attestation artifacts.
2. Implement the approved change and commit it. This is the Stage 05 candidate SHA.
3. Write and commit the Stage 05 implementation report, attest it, then complete Stage 05 with `--candidate-sha <sha>`.
4. Stage 06 audits that exact candidate. The reviewer must not be the PR author or an implementation contributor. The authenticated Stage 06 account must match `reviewer_login`, differ from the PR author account and all authenticated Stage 05/code-changing Stage 07 actors, and have write-level repository permission.
5. If Stage 07 changes source or tests, commit the fix, attest it, and complete Stage 07 with `--implementation-changed yes --candidate-sha <new-sha>`. The next transition is Stage 06; the new candidate must be audited again.
6. If Stage 07 makes no implementation change, use `--implementation-changed no`; the candidate remains unchanged.
7. Stage 08 must verify the latest audited candidate and record `--result pass` or `--result fail`. Failure routes back to Stage 07.
8. Stage 09 must reference the passing candidate and all audit/verification handoffs.

After the Stage 05 candidate commit, only the current run's referenced stage output reports and its manifest may change. Any other changed path makes the candidate stale and requires a new implementation/audit/verification cycle.

## 5. Trusted integration checks

The protected-base workflow runs on:

- `pull_request_target`: `opened`, `edited`, `synchronize`, `reopened`, `ready_for_review`.
- `issue_comment`: `created`, `edited` with the exact `/icm recheck` command from an authenticated repository writer. This re-evaluates review approvals, dismissals and other review-state changes without executing PR-controlled workflow code.

The `edited` event is intentional: edits to title/body/base metadata cause a fresh evaluation. GitHub review submissions, edits and dismissals do not trigger this privileged workflow directly; after changing review state, an authorized repository writer must comment exactly `/icm recheck` to rerun the trusted gate.

| Required status check | Purpose |
|---|---|
| `ICM trusted / Integration gate` | A trusted Check Run emitted directly on the exact PR head SHA; it passes only after trusted-base unit tests, lifecycle/evidence validation, exact-head human-review validation and authenticated provenance validation all pass. |

`ICM candidate / Untrusted CI` runs candidate tests, documentation checks and applicable Rust gates under the ordinary `pull_request` event. It is not a substitute for the trusted checks and must not be treated as a trust anchor.

The existing Documentation integrity workflow remains an additional structure/link check. It is not semantic engineering evidence.

## 6. Executor, authenticated actor and Git attribution

These are three different concepts:

| Identity | Meaning | Source |
|---|---|---|
| Executor | Human, agent or automation that performed the work | Declared in the stage event as `actor_login` and `executor_kind` |
| Authenticated actor | GitHub account that authenticated the stage transition | Trusted `workflow_dispatch` event context and its workflow run metadata |
| Git author/committer | Account associated by GitHub with commit author/committer metadata | GitHub commit API |

Git author/committer metadata is supplemental attribution only. It is not proof of who authenticated, approved or performed a stage. The trusted attestation is bound to the exact run, sequence, stage, report path and SHA-256 digest, candidate SHA, immutable PR base, PR head ancestry and GitHub Actions workflow run identity.

The GitHub API can establish a human-type account, stable account ID and repository permission. The trusted provenance gate rejects Stage 06 accounts matching the PR author or authenticated Stage 05/implementation-changing Stage 07 actors. It cannot establish that two different GitHub accounts are controlled by two different people. The requirement for a genuinely independent human reviewer therefore remains a governance check: linked or self-controlled alternate accounts must not be treated as independent approval. The automated reviewer gate must not be represented as proof of real-world individual identity.

## 7. Branch protection is mandatory

GitHub Actions can report failure; it cannot prevent direct updates to an unprotected branch. The repository owner must configure a `main` ruleset/protection rule and require:

- pull requests before merge;
- at least one approving review from an eligible reviewer with write permission;
- dismissal of stale approvals when new commits are pushed;
- approval of the most recent reviewable push;
- up-to-date branches before merge;
- `ICM trusted / Integration gate` (the check-run source must be GitHub Actions);
- force-push and branch-deletion blocks;
- administrators included and no bypass actors.

The repository ruleset is an external owner action and remains pending until configured and verified.

## 8. Local validation

Validate an in-progress run:

```sh
python3 scripts/ci/icm_run.py validate \\
  --manifest workspaces/nullwarden-engineering/runs/<run-id>/run.json
```

Final integration validation is performed by the trusted base workflow using the live PR base and head SHA. A local validation is not integration approval. If `main` advances, start a new run from the updated main revision rather than silently changing an immutable base SHA.

Rust CI remains conditional until Rust product packages exist. Phase 01 must add dependency, licence, secret, SAST and supply-chain checks required by its plan; later phases add fuzz and platform tests.
