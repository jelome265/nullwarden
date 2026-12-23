# Process environment change

**State:** ghost / anticipated impact.  
**Trigger:** Change to run command, profile selection, env merging or process spawning.  
**First-order impact:** Disclosure boundary, child/descendant access, inherited parent variables, shell injection risk, platform normalization and NW-SEC-007.  
**Canonical sources:**
- [docs/security/cli-secret-exposure.md](../../docs/security/cli-secret-exposure.md)
- [docs/security/threat-model.md](../../docs/security/threat-model.md)

**Verification questions:** Is only the intended profile injected? Are secrets absent from argv/output? Are arguments passed without shell interpretation?
