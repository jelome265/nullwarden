# Documentation authority and governance

## 1. Purpose

The repository contains several kinds of documents: canonical contracts, ICM routers, working artifacts, phase plans, skills, evidence, and historical records. A path existing does not make it authoritative.

## 2. Authority classes

| Class | Meaning | Can define current requirements? |
|---|---|---|
| Canonical | Approved source of truth for a subject | Yes, within its scope |
| Contract | Normative requirement for a defined release or phase | Yes, within its scope |
| ADR | Accepted decision and rationale | Yes, for the decision it records |
| Router/context | Navigation to authoritative sources | No |
| Working artifact | Output of one ICM run | No, unless promoted through review |
| Evidence | Observed implementation or verification result | Establishes only what it directly proves |
| Historical | Prior state retained for traceability | No, not for current behavior |
| Compatibility | Explicit redirect to a canonical path | No independent authority |

## 3. Conflict handling

When a conflict is found:
1. stop relying on the conflicting claim;
2. identify both sources and their authority class;
3. inspect dates/revisions and the subject each governs;
4. determine whether one source is historical or merely a plan;
5. create a bounded ICM run or ADR when a decision is needed;
6. update the canonical source and dependent routers;
7. record the decision and verification evidence.

Never silently edit a contract merely to match incomplete code. Never invent historical decisions.

## 4. Human authority

The repository owner controls product scope, consequential architecture decisions, acceptance of residual risk, release approval, and permission to integrate changes. Agents can investigate, draft, implement, commit, and report within granted scope; they must not fabricate human review or approval.

Direct pushes are permitted only when explicitly authorized for the current work. This repository's current task authorizes direct pushes to main; that authorization does not imply that future tasks or releases may be merged without instruction.

## 5. Phase and evidence rules

Each phase file defines prerequisites, deliverables, tests, security controls, exit criteria, and deferred decisions. Phase completion requires actual evidence. Marking a phase complete requires a revision and report reference.

## 6. Change policy

Product boundary, cryptography, persisted file format, secret exposure, recovery semantics, supported operating systems, and release guarantees are consequential decisions. They require an ADR or explicit amendment to an existing ADR and compatibility/security analysis.
