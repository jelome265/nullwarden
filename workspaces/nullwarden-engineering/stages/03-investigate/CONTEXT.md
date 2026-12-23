# Stage 03 — Investigate

**One job:** establish the actual repository state and relevant existing contracts before implementation planning.

## Inputs

- Working: Stage 01 brief and Stage 02 research memo.
- Reference: docs/README.md and routed canonical sources.
- Reference: security context when run is security-relevant.
- Reference: references/investigation-template.md.

## Process

1. Record candidate branch, commit SHA and working-tree state.
2. Inspect relevant source, tests, Cargo manifests, lockfile, workflows and docs.
3. Trace actual data flow from input through validation, core operation, persistence and output.
4. Identify ownership boundaries, trust boundaries, plaintext lifetime, file lifetime and concurrency semantics.
5. Identify existing abstractions and tests before proposing new ones.
6. Inspect failure paths: malformed input, wrong key, filesystem errors, process errors, concurrency and resource exhaustion.
7. Compare implementation with canonical contract and distinguish missing implementation from missing proof.
8. For relevant controls, produce control → current path → test/evidence → gap.
9. Record contradictions, dependencies, platform uncertainty and likely change surface.
10. Write investigation findings.

## Human check

Correct factual misunderstandings and resolve any authority conflict before plan approval. Do not accept a guessed implementation path.

## Output

`stages/03-investigate/output/[run-slug]-investigation.md`.

## Stop conditions

Do not plan a change against an unverified source revision, missing required handoff, or unresolved contract conflict.
