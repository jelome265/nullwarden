# Reveal secret

**State:** ghost  
**Trigger:** User explicitly requests one secret value.  
**Input:** Profile/name and passphrase.  
**Movement:** Unlock → locate one secret → write exact value to stdout only → release local references as practical.  
**Output:** Deliberately disclosed plaintext.  
**Failure boundary:** Ordinary messages/errors do not include the value. Caller is responsible for terminal redirection and downstream capture.  
**Canonical sources:**
- [docs/security/cli-secret-exposure.md](../../docs/security/cli-secret-exposure.md)

**Evidence:** No executable path exists at the documentation baseline.
