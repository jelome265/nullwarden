# Local vault file

**State:** ghost  
**Responsibility:** User-controlled filesystem object that stores encrypted vault bytes.  
**Relationships:** encrypted envelope; CLI process.  
**Canonical sources:**
- [docs/architecture/system-architecture.md](../../docs/architecture/system-architecture.md)
- [docs/architecture/vault-file-format.md](../../docs/architecture/vault-file-format.md)

**Note:** File permissions, locking and atomic replacement are required but not implemented.
