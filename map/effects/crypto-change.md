# Cryptographic construction change

**State:** ghost / anticipated impact.  
**Trigger:** Change to KDF, cipher, nonce, AAD, key length, randomness or secret-memory wrapper.  
**First-order impact:** Envelope compatibility, unlock cost, key lifecycle, NW-SEC-001/002/003/006, test vectors, migrations and release claims.  
**Canonical sources:**
- [docs/security/cryptography-and-key-management.md](../../docs/security/cryptography-and-key-management.md)
- [docs/architecture/vault-file-format.md](../../docs/architecture/vault-file-format.md)

**Verification questions:** Was the algorithm researched? Are old vaults readable/migratable? Are vectors/tamper tests updated? Are parameters bounded and benchmarked?
