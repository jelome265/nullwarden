# Phase 08 — Release and distribution

**Status:** Planned  
**Goal:** Produce trustworthy, attributable, documented v1 binaries and release evidence.

## Preconditions

- Phase 07 security and independent verification gates pass.
- Version, supported platforms, license, release notes and user documentation are approved.
- No unresolved release-blocking audit findings.

## Scope

- versioned Core/CLI release metadata;
- supported target build matrix;
- reproducible CI build;
- artifact checksums and provenance/attestation where supported;
- release documentation and upgrade policy;
- backup, recovery, deletion and endpoint-risk guidance;
- distribution and vulnerability response process.

## Work breakdown

1. Declare platform and architecture support only for targets tested end-to-end.
2. Build release binaries in clean pinned CI environments.
3. Record source commit, rustc/Cargo versions, target triples, Cargo.lock digest, feature set and build workflow run.
4. Produce SHA-256 checksums and provenance/attestation where supported. Do not claim bit-for-bit reproducibility unless independently compared.
5. Verify release artifacts against their published checksums and source revision.
6. Run the release security gate against the exact tagged revision and artifact.
7. Create release notes covering format compatibility, known limitations, recovery and backup responsibilities.
8. Document that passphrase loss is unrecoverable, old snapshots may be restored, deletion is not forensic erasure, and endpoint compromise exposes plaintext.
9. Document installation, vault path, permissions, import warning, process-injection warning, supported OS and uninstall behavior.
10. Tag and publish only after explicit human release approval.
11. Archive the release evidence and preserve a clear rollback/revocation procedure for a compromised artifact.

## Security controls

NW-SEC-001 through NW-SEC-010. NW-SEC-009 is the primary artifact integrity control.

## Required evidence

- signed/tagged source revision where configured;
- pinned toolchain and lockfile digest;
- build workflow/run IDs and target matrix;
- artifact hashes and provenance;
- exact-revision test, audit and scanner evidence;
- final security-control register dispositions;
- release notes and user security documentation;
- human release approval.

## Exit criteria

A user can obtain a binary, verify its source/release identity and checksum, install it on a supported platform, initialize a local encrypted vault, use the documented workflows, and understand the limitations. Release is not complete without an attributable artifact and explicit approval.

## Deferred

Cloud, sync, team-sharing, managed secret rotation, password-manager features and GUI are not part of this release or implied by its version number.
