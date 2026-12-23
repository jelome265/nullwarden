# Nullwarden Engineering Review Skill

Use during Stage 06 or an explicitly requested review-only run.

## Review method

For every material requirement trace:

~~~text
requirement / invariant
 -> source implementation path
 -> test or direct evidence
 -> disposition
~~~

Review:
- product scope and Core/CLI ownership;
- trust boundaries and plaintext lifetime;
- key derivation, AEAD nonce/AAD and format validation;
- resource limits before KDF and allocation;
- vault file permission, locking, atomic replacement and crash paths;
- profile/secret invariants and identifier normalization;
- CLI prompts, stdout/stderr, argv, errors and child environment;
- dotenv parser ambiguity, bounds and atomicity;
- concurrency, process behavior and platform differences;
- dependency/CI/release supply chain;
- docs, ADR and phase consistency.

## Finding quality

Each finding includes stable ID, severity, requirement, exact file/symbol/line where possible, reproduction or evidence, impact, root cause, affected control, recommended minimal fix, regression test and residual risk.

Separate fact, inference, assumption, recommendation and unresolved decision. Do not infer correctness from naming, comments, code coverage, mock-only tests or green CI. Do not approve your own work or fabricate human review.
