# Stage 07 — remediation report

**Run ID:** nullwarden-documentation-baseline-2026-12-23

| Finding | Disposition | Change | Remaining evidence |
|---|---|---|---|
| NW-DOC-001 | Fixed | Corrected relative phase links in child-process-environment, run-child-process and import-dotenv map cards | Full local link scan remains NOT EVIDENCED |
| NW-DOC-002 | Fixed | Changed ADR-0003/0004 to Proposed and clarified crypto direction | Current status inspected |
| NW-DOC-003 | Fixed | Added docs/product/open-decisions.md and clarified proposals in v1 scope/product docs | Decision register present |
| NW-DOC-004 | Open | Full checkout checker and fresh-agent review remain unperformed | Requires checkout and separate agent |
| NW-DOC-005 | Expected scope boundary | Core/CLI runtime deferred; runtime controls explicitly NOT IMPLEMENTED | Requires phases 01–08 |

The CLI disclosure contract now explicitly states environment variables are not confidential IPC. The proposed process-run workflow is a convenience for compatible apps, not endpoint isolation.

The RFC 9106 2 GiB and 64 MiB recommendation distinction is recorded. No KDF profile or AEAD is final.

Documentation/checker changes require a new independent Stage 06 audit. This report does not provide that independence. No security risk acceptance is claimed.
