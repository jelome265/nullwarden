# ICM state and integration enforcement

**Status:** Normative engineering workflow control.  
**Implementation:** `scripts/ci/icm_run.py` and `scripts/ci/check_pr_review.py`.  
**Integration workflow:** `.github/workflows/icm-integration.yml`.

## 1. Enforcement boundary

Every engineering pull request targeting `main` must carry exactly one machine-readable run manifest:

`workspaces/nullwarden-engineering/runs/<run-id>/run.json`.

Initialize it before Stage 01:

```sh
python3 scripts/ci/icm_run.py init \
  --run-id <lowercase-run-slug> \
  --actor-login <github-login> \
  --security-relevant yes
```

The manifest is the transition ledger. Do not hand-edit it. Complete transitions only through `icm_run.py complete`. CI replays the event history and checks each stage artifact, its SHA-256 digest, its preceding handoffs, the candidate commit ancestry and the final candidate-to-PR-head diff.

## 2. State machine

Normal progression:

`01-select → 02-research → 03-investigate → 04-plan → 05-implement → 06-audit → 07-remediate → 08-verify → 09-deliver`

Controlled remediation loops:

- Stage 07 with `implementation_changed: true` requires a new candidate SHA and returns to Stage 06.
- Stage 07 with `implementation_changed: false` preserves the candidate SHA and proceeds to Stage 08.
- Stage 08 with `result: fail` returns to Stage 07.
- Stage 08 with `result: pass` proceeds to Stage 09.
- Stage 09 marks the run `ready_for_integration`; it does not approve or merge a pull request.

The validator rejects skipped or out-of-order stages, missing/invalid reports, changed report hashes, incomplete handoffs, self-audit, unapproved candidate drift, remediation that skips re-audit and incomplete final runs.

## 3. Stage completion

For every stage, create a report in its existing output directory with the run ID as the filename prefix. Use the stage template and include the required headings and run ID.

Example:

```sh
python3 scripts/ci/icm_run.py complete \
  --manifest workspaces/nullwarden-engineering/runs/<run-id>/run.json \
  --stage 01-select \
  --artifact workspaces/nullwarden-engineering/stages/01-select/output/<run-id>-brief.md \
  --actor-login <github-login>
```

Each successful transition records the artifact path, SHA-256, actor declaration, time, stage-specific evidence and the full preceding handoff list. Commit the report and updated manifest together, or commit the report first and then commit only the manifest update. Every manifest commit after genesis must append exactly one event; prior events and immutable run metadata cannot be rewritten. A manifest commit may contain only the manifest and that transition's report. CI confirms that the report is present with the recorded digest in that manifest commit's tree. A later edit to a recorded report makes validation fail.

## 4. Candidate revision protocol

1. Complete Stages 01–04 and commit their reports and manifest.
2. Implement the approved change and commit it. This is the Stage 05 candidate SHA.
3. Write the Stage 05 implementation report in a later commit, explicitly naming that candidate SHA, then complete Stage 05 with `--candidate-sha <sha>`.
4. Stage 06 audits that exact candidate. Its reviewer must differ from every implementation author/committer in the base-to-candidate history. Commits that contain only the current run's manifest or run-prefixed Stage output reports are treated as evidence commits, not implementation contributions; a commit mixing evidence with other changes remains an implementation contribution.
5. If Stage 07 changes source or tests, commit the fix and complete Stage 07 with `--implementation-changed yes --candidate-sha <new-sha>`. The next transition is Stage 06; the new candidate must be audited again.
6. If Stage 07 makes no implementation change, use `--implementation-changed no`; the candidate remains unchanged.
7. Stage 08 must verify the latest audited candidate and record `--result pass` or `--result fail`. Failure routes back to Stage 07.
8. Stage 09 must reference the passing candidate and all audit/verification handoffs.

After the Stage 05 candidate commit, only the current run's referenced stage output reports and its manifest may change. Any other changed path makes the candidate stale and requires a new implementation/audit/verification cycle. The validator binds all candidate-bearing reports to the exact candidate SHA.

## 5. Integration checks

The `.github/workflows/icm-integration.yml` workflow runs on PR creation/update and review submission/edit/dismissal. Required checks are:

| Check name | Purpose |
|---|---|
| `ICM / State and evidence` | Replays the nine-stage state machine, verifies all report hashes and handoffs, and checks exact candidate revision/no later source changes |
| `ICM / Independent human review` | Requires the Stage 06 auditor to submit an actual GitHub `APPROVED` review on the exact current PR head; reviewer must be a human GitHub user, not the PR author or any contributor to implementation commits through the final candidate, and must have write/maintain/admin permission. The Stage 05/07 actor must match the GitHub identity on the final candidate commit. |
| `ICM / Relevant implementation CI` | Runs `cargo fmt`, `cargo check`, `cargo test` and `cargo clippy` when Rust product files change; requires a pinned Rust toolchain |

The existing Documentation integrity workflow remains an additional structure/link check. It is not semantic engineering evidence.

## 6. Local validation

Validate an in-progress run:

```sh
python3 scripts/ci/icm_run.py validate \
  --manifest workspaces/nullwarden-engineering/runs/<run-id>/run.json
```

Final integration validation:

```sh
python3 scripts/ci/icm_run.py validate \
  --manifest workspaces/nullwarden-engineering/runs/<run-id>/run.json \
  --integration \
  --head-sha <pull-request-head-sha>
```

Integration validation requires all nine stages, passing Stage 08, the latest Stage 06 audit covering the final candidate, no unapproved changes after that candidate, and an exact match between the manifest base SHA and the current PR base SHA. If main advances, start a new run from the updated main revision rather than silently changing an existing run's immutable base.

## 7. GitHub branch protection is mandatory

GitHub Actions can report failure; it cannot stop a direct push to an unprotected branch. The repository owner must configure protection for `main` and require all three checks above before this becomes a hard integration barrier.

Configure a `main` branch ruleset/protection rule to:

- require a pull request before merging;
- require at least one approving review from a user with write permission;
- dismiss stale approvals when new commits are pushed;
- require approval of the most recent reviewable push;
- require branches to be up to date before merging;
- require `ICM / State and evidence`, `ICM / Independent human review` and `ICM / Relevant implementation CI`;
- block force pushes and branch deletion;
- include administrators and disallow bypasses.

Do not use the implementation author as a review substitute. A reviewer must be a separate GitHub human account with write permission. If no eligible independent reviewer exists, integration remains blocked.

## 8. Trust boundaries

- Local `--actor-login` is a declaration. At PR integration, the reviewer gate binds the genesis `created_by` and each appended event's `actor_login` to the GitHub author/committer identity on the corresponding manifest commit. Stage 05/07 actors must also match the GitHub identity on their candidate code commit.
- GitHub review is checked against the exact current PR head. Approval of an earlier commit is stale.
- The PR base SHA must equal the run's immutable base SHA. A run cannot be transplanted onto a different base revision.
- Branch protection is the server-side barrier. Without it, users with direct push rights can bypass PR checks.
- Hashes prove report bytes have not changed since they were recorded; append-only Git history prevents a later manifest commit from rewriting previously recorded events. GitHub commit identity checks bind declared stage actors to transition commits. None of these checks proves report claims are true.
- The workflow cannot prove an agent's hidden reasoning or prevent dishonest reporting. It rejects missing/inconsistent evidence and requires a separate human reviewer before integration.
- Rust CI is conditional until Rust product packages exist. Phase 01 must add the additional dependency, licence, secret, SAST and supply-chain checks specified by its plan; later phases add fuzz and platform tests.
