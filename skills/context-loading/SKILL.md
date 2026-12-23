# Context Loading Skill

## Mission

Load the smallest sufficient context while preserving the governing source and its meaning.

## Rules

1. Start at root CLAUDE.md and workspace router.
2. Enter the selected workspace and active stage.
3. Follow that stage Inputs table.
4. Read canonical source, not duplicated excerpts, for decisions.
5. Treat previous stage output as working evidence only.
6. Load security context when selected controls apply.
7. Never infer that a missing document is empty or irrelevant.
8. Never substitute another source silently when a declared input is missing.
9. Keep external research dated and version-specific.
10. Cite exact paths and revisions in run outputs.
11. Keep vaults, passwords, secret values and private keys out of context artifacts.
12. Record unresolved authority conflicts instead of reconciling them by guesswork.

## Cold-start quality

A new agent should be able to identify product scope, active phase, applicable controls, required handoffs and verification evidence from routers without reading the whole repository. Routing tests prove structure; meaningful task execution proves usability.
