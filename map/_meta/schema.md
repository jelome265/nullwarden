# System Map schema

## Object card
Required: title, state (live/leftover/ghost), responsibility, canonical source references, relationships and last-evidence reference. Object cards describe nouns and route to their owner. They do not repeat the data model or implementation contract.

## Process card
Required: title, state, trigger, input, ordered movement, output, failure boundary, related objects, canonical contract and implementation/test evidence. Only executable movements may be live. Proposed flows remain ghost.

## Effect card
Required: title, change trigger, directly affected objects/processes, first-order consequence, canonical authority and verification question. Effects are impact hypotheses until checked against implementation.

## State semantics
- live requires current source and direct test evidence;
- leftover requires evidence that it remains present but is no longer the main path;
- ghost means no executable evidence exists.

Use exact relative links. Do not make unsupported implementation claims.
