# Persistence protocol change

**State:** ghost / anticipated impact.  
**Trigger:** Change to lock, temporary-file, atomic-replacement, permissions or filesystem path behavior.  
**First-order impact:** Data-loss risk, concurrent writer semantics, access control, crash recovery, platform support and NW-SEC-005/010.  
**Canonical sources:**
- [docs/architecture/system-architecture.md](../../docs/architecture/system-architecture.md)
- [docs/architecture/vault-file-format.md](../../docs/architecture/vault-file-format.md)

**Verification questions:** Can a failure corrupt the canonical vault? Can concurrent writers lose updates? Are platform-specific semantics tested?
