# Vault format change

**State:** ghost / anticipated impact.  
**Trigger:** Change to envelope or plaintext payload schema.  
**First-order impact:** Parsing, compatibility, AAD, data migration, backup safety, rollback and parser resource bounds.  
**Canonical sources:**
- [docs/architecture/vault-file-format.md](../../docs/architecture/vault-file-format.md)
- [docs/architecture/data-model.md](../../docs/architecture/data-model.md)

**Verification questions:** Are malformed/old files rejected or migrated explicitly? Does failure preserve original bytes? Are all header fields authenticated?
