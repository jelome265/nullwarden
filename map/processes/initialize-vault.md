# Initialize vault

**State:** ghost  
**Trigger:** User explicitly invokes vault initialization.  
**Input:** Target path and passphrase acquired through hidden terminal input.  
**Movement:** Validate path → refuse unintended overwrite → generate salt → derive key → encrypt initial payload → durable create → reopen/verify.  
**Output:** One valid encrypted vault file.  
**Failure boundary:** Randomness, KDF, crypto, permissions or filesystem failure must not leave a misleading success or overwrite existing data.  
**Canonical sources:**
- [docs/architecture/system-architecture.md](../../docs/architecture/system-architecture.md)
- [docs/security/cryptography-and-key-management.md](../../docs/security/cryptography-and-key-management.md)

**Evidence:** No executable path exists at the documentation baseline.
