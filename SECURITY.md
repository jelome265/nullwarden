# Security policy

## Supported security baseline

The current supported product baseline is the local-only v1 design. Until a release is published, there is no claim of a production-supported binary or security certification.

## Reporting

Report suspected vulnerabilities privately to the repository owner through a suitable private GitHub security reporting channel where available. Do not create a public issue containing exploit details, real secrets, personal data, a real vault file, or live credentials.

A useful report includes:
- affected revision, release, operating system, and architecture;
- component and affected security control ID, if known;
- prerequisites and threat actor capability;
- reproducible steps using synthetic data;
- expected and observed behavior;
- potential impact and any known workaround;
- whether the issue is reproducible on current main.

Never attach a real vault or secret. Replace sensitive material with synthetic canary values.

## Security design authorities

- docs/security/threat-model.md
- docs/security/cryptography-and-key-management.md
- docs/security/security-control-register.md
- docs/security/cli-secret-exposure.md
- docs/engineering/testing-strategy.md
- skills/security-engineering/SKILL.md
- skills/offensive-security/SKILL.md

## Disclosure boundaries

Nullwarden v1 encrypts data at rest but must decrypt values to use them. Do not report expected disclosure to a deliberately invoked child process as a vulnerability by itself. Do report unintended disclosure through argv, default output, logs, crash artifacts, malformed-vault handling, cross-profile injection, or failed-write data loss when reproducible.

## No guarantees

No statement in this policy guarantees absolute secrecy, protection on a compromised endpoint, forensic erasure, rollback detection, or certification. Those properties are specifically constrained in the threat model.
