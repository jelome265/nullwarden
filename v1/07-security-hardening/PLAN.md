# Phase 07 — Security hardening and independent verification

**Status:** Planned  
**Goal:** Challenge the complete v1 trust boundaries and close defects with reproducible, revision-bound evidence.

## Preconditions

- Phases 02–06 implementation exists.
- The control register is populated with actual source and test paths.
- Disposable test environments and synthetic canary values are available.
- Audit and offensive-security skills are applied.

## Scope

- Threat-model re-evaluation against actual code;
- controls NW-SEC-001 to NW-SEC-010;
- malformed-input fuzzing and resource abuse;
- filesystem and process-boundary adversarial tests;
- dependency and source scans;
- independent exact-revision audit;
- remediation and re-audit.

## Work breakdown

1. Map every asset and trust boundary to actual code paths.
2. Inventory every secret-bearing type, conversion, clone, formatting implementation, output sink and process boundary.
3. Challenge the encrypted envelope with bit flips, truncated data, unknown algorithms, extreme values, duplicate fields and KDF abuse attempts.
4. Challenge filesystem semantics: symlinks, path changes, lock races, temp file permissions, failed replace and stale temp cleanup.
5. Challenge CLI: secret argv, prompt echo, output leaks, error leaks, import parser bypasses, child profile confusion and shell metacharacters.
6. Execute controlled fuzz/property suites with strict resource budgets.
7. Execute cargo audit/deny, secret scanning and Rust SAST on exact candidate revision.
8. Record all scanner failures/skips as not evidenced; investigate findings rather than suppressing them.
9. Conduct independent semantic review against canonical contracts and build requirement → implementation → test/evidence matrix.
10. Remediate confirmed issues, add regressions, re-run scans and attacks, and re-audit.
11. Verify no unresolved release-blocking findings remain.

## Security controls

All NW-SEC-001 through NW-SEC-010 apply. For controls whose implementation does not exist, record Not Applicable to current attack surface with evidence rather than false pass. At release all applicable control rows need a disposition.

## Required evidence

- exact source commit and changed-file inventory;
- threat/control/implementation/test matrix;
- actual test commands and results;
- scanner version, config, workflow run and result;
- fuzz corpus/run duration/limits;
- finding ID, severity, reproduction, root cause, owner, fix and regression evidence;
- audit status PASS/PARTIAL/FAIL/N/A for each requirement;
- residual risk and explicitly authorized acceptance where applicable.

## Exit criteria

No unresolved Critical/High security finding. No material NW-SEC control is marked verified without real evidence. All remediation-changing work has been re-audited. Platform and endpoint limitations are clearly documented. Human review and residual-risk decisions are real and attributable.

## Deferred

Third-party penetration certification and external bug-bounty program are not claimed. Cloud-specific attack surfaces do not exist in v1.
