# Unlock and read vault

**State:** ghost  
**Trigger:** User requests a vault operation.  
**Input:** Bounded encrypted file and hidden passphrase input.  
**Movement:** Read bounded bytes → validate public metadata → resolve allowed KDF profile → derive key → authenticate/decrypt → validate complete payload → expose only requested result.  
**Output:** Validated in-memory vault for one invocation.  
**Failure boundary:** Wrong passphrase, tampering, unsupported version and malformed payload fail without partial plaintext.  
**Canonical sources:**
- [docs/architecture/vault-file-format.md](../../docs/architecture/vault-file-format.md)
- [docs/security/cryptography-and-key-management.md](../../docs/security/cryptography-and-key-management.md)

**Evidence:** No executable path exists at the documentation baseline.
