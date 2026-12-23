# Agent Instructions

This file is the repository-level entry point for ChatGPT and other coding agents that support `AGENTS.md`.

## Required first steps

1. Read the root-level [`CLAUDE.md`](CLAUDE.md) in full before performing repository work.
2. Treat `CLAUDE.md` as the canonical authority for repository instructions, product invariants, architecture, security requirements, engineering standards, and workflows.
3. Follow its required routing order. In particular, read [`workspaces/CLAUDE.md`](workspaces/CLAUDE.md) and select the appropriate workspace before proceeding.
4. Load the applicable workspace context, active ICM stage, authoritative documents, and skills required by that route.
5. Inspect the current repository state and relevant evidence before proposing or making changes.

## Instruction precedence

- `CLAUDE.md` is authoritative; this file only directs agents to it.
- Do not duplicate, override, or independently redefine repository policy here.
- If this file appears to conflict with `CLAUDE.md`, follow `CLAUDE.md` and record the conflict for correction.
- Do not begin implementation, modification, or review until the required instructions and applicable routing context have been loaded.

Canonical product, architecture, security, engineering, and decision documents are indexed in [`docs/README.md`](docs/README.md).
