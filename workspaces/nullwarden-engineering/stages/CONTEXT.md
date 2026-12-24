# Engineering stage index

Follow the current stage context and consume the exact preceding handoff. Do not bulk-load all stages for an ordinary task. Every run must be initialized and transitioned through `scripts/ci/icm_run.py`; see `../ENFORCEMENT.md`.

| Stage | Context | Purpose | Output |
|---|---|---|---|
| 01 Select | 01-select/CONTEXT.md | Bound request, scope and evidence | output/[run]-brief.md |
| 02 Research | 02-research/CONTEXT.md | Verify external claims and decisions | output/[run]-research.md |
| 03 Investigate | 03-investigate/CONTEXT.md | Establish actual repository state | output/[run]-investigation.md |
| 04 Plan | 04-plan/CONTEXT.md | Define implementable change contract | output/[run]-plan.md |
| 05 Implement | 05-implement/CONTEXT.md | Execute approved plan | output/[run]-implementation.md |
| 06 Audit | 06-audit/CONTEXT.md | Independent semantic/security review | output/[run]-audit.md |
| 07 Remediate | 07-remediate/CONTEXT.md | Disposition and fix findings | output/[run]-remediation.md |
| 08 Verify | 08-verify/CONTEXT.md | Verify exact final revision | output/[run]-verification.md |
| 09 Deliver | 09-deliver/CONTEXT.md | Produce handoff and integration record | output/[run]-delivery.md |

A source change after Stage 06 requires another Stage 06 audit before Stage 08. Stage reports are working artifacts, not canonical product or architecture authority.
