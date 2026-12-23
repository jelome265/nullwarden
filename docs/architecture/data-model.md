# Vault data model

**Status:** Proposed target domain model. The user confirmed local secret management and the Core/CLI split; the profile model, default-profile invariant, identifier grammar and UTF-8-only value rule remain proposals pending the relevant open decisions.

## 1. Domain model

The proposed domain contains a vault, profiles, and named secret values. If the profile model is not accepted, simplify the domain rather than implementing it by inertia.

~~~text
Vault
  vault_id
  format_version
  profiles: ProfileName -> Profile

Profile
  name
  secrets: SecretName -> SecretValue

Secret
  name
  value
~~~

The serialized plaintext payload is encrypted as one authenticated unit. The envelope does not expose profile names or secret names.

## 2. Invariants

1. A vault contains a valid schema version.
2. A vault always contains the built-in default profile.
3. Profile identifiers are unique after v1 normalization.
4. Secret names are unique within a profile under the portable environment-name comparison rule.
5. Secret names satisfy the portable uppercase ASCII identifier grammar.
6. Values are UTF-8 and cannot contain NUL.
7. Values are never returned by profile-list or secret-list operations.
8. Deleting a profile or secret is an explicit mutation.
9. A process injection operation selects exactly one profile.
10. A malformed or partially authenticated payload is never made available to the caller.

## 3. Identifier policy

Profile names are bounded lowercase ASCII identifiers. The v1 grammar is a lowercase letter or digit first, followed by lowercase letters, digits, hyphen, underscore, or period; leading/trailing separators and empty values are rejected. The maximum profile-name length is 64 bytes.

Secret names use the portable environment form: first character A-Z or underscore, followed by A-Z, digits, or underscore. The maximum secret-name length is 128 bytes. This avoids cross-platform case-collision ambiguity and shell-specific parsing behavior.

The implementation must centralize these validators in Core. The CLI may provide early feedback but cannot be the only enforcement point.

## 4. Value representation

V1 values are UTF-8 strings. Empty strings are valid. NUL is invalid because it cannot be represented safely in the target process environment. Multiline values may be stored, but the CLI import grammar and child-process behavior must be tested before claiming support for them.

Values must not implement ordinary Display or Debug output. Secret access should be explicit through a narrow exposure method or closure. Prefer a secret wrapper that redacts Debug and applies zeroization where its guarantees are understood.

## 5. Time and audit metadata

V1 does not require per-secret timestamps, usage telemetry, version history, or an audit-event ledger. Such fields add complexity and metadata without an established v1 user need. Vault-format compatibility does require a schema/version identifier.

A future audit/history feature must define whether the metadata is encrypted, how it is updated atomically, and how it affects rollback detection. The v1 file format does not claim rollback resistance.

## 6. Deletion semantics

Removing an entry removes it from the next encrypted snapshot. It does not guarantee forensic erasure from prior filesystem blocks, filesystem snapshots, backups, swap, hibernation files, crash dumps, or copies previously made by another process. User-facing documentation must state this limitation.

## 7. Serialization rules

- Use one explicitly chosen serialization format and version it.
- Reject unknown required fields and unsupported schema versions unless forward-compatible behavior is proven safe.
- Bound input size before deserialization.
- Reject duplicate map keys or ambiguous encodings.
- Do not deserialize untrusted data directly into types that allow unbounded allocations.
- Do not use default values to silently repair malformed security metadata.
