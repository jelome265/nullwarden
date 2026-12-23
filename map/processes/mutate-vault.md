# Mutate vault

**State:** ghost  
**Trigger:** User creates, replaces or removes a profile/secret.  
**Input:** Explicit mutation request and passphrase.  
**Movement:** Acquire exclusive lock → reload latest vault → validate mutation → serialize bounded payload → encrypt with fresh nonce → sync temp file → atomically replace → release lock.  
**Output:** New valid encrypted snapshot.  
**Failure boundary:** Failed mutation preserves previous valid snapshot; concurrent writers cannot silently lose updates.  
**Canonical sources:**
- [docs/architecture/system-architecture.md](../../docs/architecture/system-architecture.md)
- [docs/architecture/vault-file-format.md](../../docs/architecture/vault-file-format.md)

**Evidence:** No executable path exists at the documentation baseline.
