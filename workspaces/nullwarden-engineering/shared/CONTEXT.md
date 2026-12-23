# Shared engineering context router

This layer routes stable engineering context. It must not duplicate the canonical contracts.

| Concern | Destination | Use |
|---|---|---|
| Governance and authority | governance-context/CONTEXT.md | Source hierarchy, human approval and workflow policy |
| Product and scope | product-context/CONTEXT.md | Product definition, v1 scope, terms and non-goals |
| Technical architecture | technical-context/CONTEXT.md | Components, data model, vault format, local persistence |
| Security | security-context/CONTEXT.md | Threat model, controls, cryptography, secret exposure |
| Phase sequencing | phase-context/CONTEXT.md | Current v1 phase plan and status |
| Integration/external | external-context/CONTEXT.md | Current standards, crate docs, OS behavior and providers if introduced |

Load the relevant child router, then the exact source files and sections it names. These are catalogs, not a second policy corpus.
