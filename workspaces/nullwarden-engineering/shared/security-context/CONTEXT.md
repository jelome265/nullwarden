# Security context router

| Subject | Source | What it governs |
|---|---|---|
| Threats and assumptions | docs/security/threat-model.md | Assets, attackers and residual risk |
| Cryptographic policy | docs/security/cryptography-and-key-management.md | Proposed KDF, AEAD, key lifecycle |
| Control IDs | docs/security/security-control-register.md | NW-SEC-001 through NW-SEC-010 |
| CLI disclosure | docs/security/cli-secret-exposure.md | Prompts, output, import and process environment |
| Security tests | docs/engineering/testing-strategy.md | Real-boundary and negative evidence |
| Defensive skill | skills/security-engineering/SKILL.md | Control implementation and scanning |
| Offensive skill | skills/offensive-security/SKILL.md | Authorized adversarial challenges |

For a security-relevant run, Stage 01 selects controls. Carry the IDs through every later stage. Do not load the full security corpus for a clearly unrelated change. If applicability is unclear, treat as security-relevant until documented otherwise.

The offensive skill does not authorize production, third-party, or uncontrolled network testing.
