# Import dotenv

**State:** ghost  
**Trigger:** User explicitly chooses a plaintext dotenv input file.  
**Input:** Bounded source bytes and target profile.  
**Movement:** Warn about plaintext source → parse declared grammar → validate all entries → acquire confirmation → apply as one mutation.  
**Output:** Encrypted vault snapshot updated, source file unchanged.  
**Failure boundary:** Malformed/duplicate entries cause no partial mutation; values never appear in preview/errors.  
**Canonical sources:**
- [docs/security/cli-secret-exposure.md](../../docs/security/cli-secret-exposure.md)
- [v1/06-environment-workflows/PLAN.md](../../v1/06-environment-workflows/PLAN.md)

**Evidence:** No executable path exists at the documentation baseline.
