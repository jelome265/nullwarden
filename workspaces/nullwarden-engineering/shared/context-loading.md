# Context loading policy

1. The active stage CONTEXT.md is the stage control surface.
2. Load only the files in that stage's Inputs table and any conditionally required security context.
3. Inputs are classified as Working (current run) or Reference (stable authority).
4. Previous stage outputs are working artifacts, not canonical architecture or product truth.
5. Canonical rules come from docs/ and accepted ADRs.
6. Routers select context; they do not replace source documents.
7. Large lists must have their own CONTEXT.md router.
8. Keep the selected operating context bounded. If it becomes too large, split routing and preserve a single source of truth.
9. Every handoff names an exact artifact path and revision where applicable.
10. A human check is a real action performed by the repository owner or authorized reviewer. A bot, file, commit or CI workflow cannot impersonate approval.
11. A missing required input blocks the relevant conclusion; do not silently substitute another file.
12. Contracts describe intended behavior. Source plus tests establish implementation evidence.
13. A mechanical cold walk proves only routing mechanics. Cold-agent acceptance requires a fresh agent to traverse and execute a meaningful run.
14. External version or security claims require current evidence and the research date.
15. Never copy secrets, vault contents or private key material into working artifacts.
