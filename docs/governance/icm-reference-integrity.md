# ICM reference integrity

## 1. Purpose

The reference-integrity policy prevents broken routing, ambiguous document names, duplicated truth, and unsupported implementation claims.

## 2. Reference classes

A document reference must be one of canonical (current subject authority), contract (normative requirement), evidence (observed test or implementation result), historical (named prior baseline), compatibility (redirect to canonical source), or navigation (generated or maintained route to other documents).

A successful link resolution does not establish semantic authority.

## 3. Required checks

1. Relative Markdown links resolve from the referring document.
2. Reference-style Markdown links resolve.
3. Path-qualified references resolve deterministically.
4. Bare basenames resolve locally or to exactly one repository-wide target.
5. Ambiguous duplicate basenames are rejected.
6. References escaping the repository are rejected.
7. One canonical home exists for each material fact/contract.
8. Target-state plans are not labelled as implementation evidence.
9. Historical documents are clearly marked and not routed as current state.
10. External version/security claims carry source, verification date, and scope.
11. ICM stage outputs and required templates exist.
12. Routing files point to actual current paths.

## 4. Semantic integrity

When code and documentation disagree:
- identify whether the document is canonical, target-state, historical, or evidence;
- use the source hierarchy in docs/README.md;
- do not weaken an approved contract to fit an incomplete implementation;
- record the code/document gap in the active ICM audit/remediation artifact;
- do not claim implementation completion because a contract exists.

## 5. Automation

`scripts/ci/check-icm-workspace` is the standard-library Python checker. It validates the required root/workspace/stage/phase/map paths and local Markdown reference paths. Run it from any working directory with `python3 scripts/ci/check-icm-workspace --inventory`. Use `--links-only` for isolated link-checker tests. The companion tests are in `scripts/ci/tests/test_check_icm_workspace.py` and run with `python3 -m unittest discover -s scripts/ci/tests`.

The checker is mechanical. It does not decide whether a resolved link is semantically correct, whether a router loads sufficient context, or whether an implementation claim is true. The engineering-review skill and Stage 06 must perform semantic review.

Stage transition and evidence integrity are enforced separately by `scripts/ci/icm_run.py` and `.github/workflows/icm-integration.yml`. Every bounded engineering run must have a manifest under `workspaces/nullwarden-engineering/runs/`; the CLI validates ordered transitions and immutable report digests, while PR CI checks exact candidate revisions. See [ICM enforcement](../../workspaces/nullwarden-engineering/ENFORCEMENT.md).

## 6. Repair rules

When a required path is missing, stop the authority chain at that point. Identify the nearest authoritative source and either repair the path or create an explicitly labelled new contract. Do not fabricate historical recovery. Generated indexes must be refreshed after file moves.
