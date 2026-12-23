# Shared engineering context router

This layer routes stable engineering context. It must not duplicate the canonical contracts.

| Concern | Destination | Use |
|---|---|---|
| Governance and authority | governance-context/CONTEXT.md | Source hierarchy, human approval and workflow policy |
| Product and scope | product-context/CONTEXT.md | Product definition, confirmed boundaries, proposals and open decisions |
| Business assumptions | business-context/CONTEXT.md | User/job hypotheses and evidence status; no invented market validation |
| Commercial model | commercial-context/CONTEXT.md | Explicit v1 non-scope for pricing, billing and business operations |
| Technical architecture | technical-context/CONTEXT.md | Components, data model, vault format, local persistence |
| Security | security-context/CONTEXT.md | Threat model, controls, cryptography, secret exposure |
| External integration | integration-context/CONTEXT.md | No hosted provider/server integration in v1; route platform APIs separately |
| Phase sequencing | phase-context/CONTEXT.md | Current v1 phase plan and status |
| External standards | external-context/CONTEXT.md | Current specifications, crate docs, OS behavior and advisories |

Load the relevant child router, then the exact source files and sections it names. These are catalogs, not a second policy corpus.
