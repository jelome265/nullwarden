# Nullwarden security control register

**Authority:** This file owns stable security-control identifiers for v1.  
**Status:** Design controls accepted; all implementation states currently NOT IMPLEMENTED.

## 1. Traceability model

Every material security control is traced through:

~~~text
Threat / requirement
  -> control ID
  -> owner and authoritative contract
  -> implementation path
  -> positive and negative test
  -> CI/release gate
  -> revision-bound evidence
  -> residual risk / exception
~~~

A contract does not prove implementation. A test proves only the path and property it actually exercises. A scanner is not a substitute for a semantic security review.

## 2. Control register

| ID | Control objective | Primary contract | Required evidence |
|---|---|---|---|
| NW-SEC-001 | Vault contents remain confidential at rest against offline file acquisition without a successful passphrase guess | Cryptography; file format | Real encrypt/decrypt tests, wrong-passphrase test, ciphertext inspection |
| NW-SEC-002 | Ciphertext and authenticated header metadata cannot be modified without detection | Cryptography; file format | Bit-flip, header-tamper, truncation and tag-failure tests |
| NW-SEC-003 | Passphrases and derived keys are not persisted or exposed through argv, logs, or ordinary formatting | CLI exposure; Rust standard | Interface tests, redaction tests, process-argument inspection |
| NW-SEC-004 | Secret values are not disclosed by default output, list, diagnostics, or error handling | CLI exposure; error/logging | Capture stdout/stderr tests with canary values |
| NW-SEC-005 | Vault files and temporary artifacts are access-restricted and mutations preserve the last valid vault | Architecture; file format | Permission tests, concurrent mutation tests, crash/failure injection |
| NW-SEC-006 | Untrusted vault data and metadata are strictly bounded before KDF, allocation, or domain use | File format; threat model | Malformed-file, oversized-input, unknown-version/profile and fuzz tests |
| NW-SEC-007 | If NW-DEC-003 is accepted, process injection exposes only the explicitly selected profile and documents inherited environment risk | V1 scope; CLI exposure | Child-process environment integration tests |
| NW-SEC-008 | If NW-DEC-002 and/or NW-DEC-004 are accepted, reveal/import operations do not silently persist or spread plaintext | V1 scope; CLI exposure | Relevant reveal/import tests, argv/history checks, output capture and user-warning checks |
| NW-SEC-009 | Dependencies, build workflows, and release artifacts remain attributable and policy-checked | Dependency policy | Locked build, advisory/license/source checks, secret scanning, artifact provenance |
| NW-SEC-010 | Failures preserve confidentiality, integrity, availability of the previous vault, and clear error semantics | Error/logging; architecture | Failure matrix, I/O fault tests, audit and verification evidence |

## 3. Ownership

- Core engineering owns cryptography, parsing, data model, persistence, and secret-memory controls.
- CLI engineering owns input/output, confirmations, and disclosure behavior; process-injection/import controls apply only if those product decisions are accepted.
- Release engineering owns dependency, workflow, provenance, and artifact evidence.
- The human repository owner approves product scope, consequential architecture decisions, risk acceptance, release readiness, and direct-main integration decisions.

## 4. Mandatory run rule

Stage 01 records whether a run is security-relevant. If yes, it selects the applicable NW-SEC IDs and preserves them through research, investigation, planning, implementation, audit, remediation, and verification.

A security run cannot pass planning without a control mapping. A material control cannot be marked implemented or verified without concrete source/test/evidence references.

## 5. Status vocabulary

- **NOT IMPLEMENTED:** no executable implementation exists.
- **IMPLEMENTED / NOT VERIFIED:** implementation exists but required proof has not run or is incomplete.
- **VERIFIED:** required tests/scans ran against the candidate revision and satisfy the contract.
- **PARTIAL:** some requirements are met but material proof or behavior is missing.
- **FAIL:** a required property is violated.
- **NOT APPLICABLE:** the relevant attack surface does not exist in the reviewed scope; rationale required.
- **RISK ACCEPTED:** a named authorized human accepted a documented residual risk. This is not a pass.

Initial repository state: NW-SEC-001 through NW-SEC-010 are **NOT IMPLEMENTED** pending code.
