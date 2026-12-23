# External research context router

Use external research when a claim depends on a current cryptographic specification, crate version/advisory, Rust toolchain, operating-system API, file replacement behavior, terminal prompt behavior, platform environment semantics, or distribution mechanism.

Preferred source order:
1. primary standards and RFCs;
2. official Rust crate/documentation and project advisories;
3. official OS/runtime documentation;
4. official OWASP/CISA/NIST guidance for the relevant control;
5. reputable technical research for unresolved trade-offs.

Record exact source, publication/update date, retrieval date, version, claim, relevance, limitations and decision impact in the Stage 02 output. Moving documentation URLs must be rechecked before implementation or release. A search result is not itself an accepted architecture decision.
