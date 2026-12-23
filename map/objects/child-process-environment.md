# Child process environment

**State:** ghost  
**Responsibility:** Proposed boundary through which one selected profile is intentionally supplied to a child process.  
**Relationships:** CLI process; profile; secret.  
**Canonical sources:**
- [docs/security/cli-secret-exposure.md](../../docs/security/cli-secret-exposure.md)
- [v1/06-environment-workflows/PLAN.md](../../v1/06-environment-workflows/PLAN.md)

**Note:** Environment values are inherited by descendants and may be visible to same-user/privileged processes.
