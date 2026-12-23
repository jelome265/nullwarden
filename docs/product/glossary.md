# Product and security glossary

| Term | Meaning in Nullwarden |
|---|---|
| Secret | A sensitive application value such as an API key, credential, token, or database password. |
| Secret name | A non-secret environment-variable identifier, for example DATABASE_URL. |
| Secret value | The plaintext value associated with a secret name. |
| Vault | The local encrypted container holding all v1 profiles and their secrets. |
| Profile | A named selection of secret names and values intended for one project or execution context. |
| Passphrase | The user-memorized input from which the vault encryption key is derived. It is not stored in the vault. |
| KDF | A key derivation function. Nullwarden uses Argon2id to derive a fixed-length encryption key from the passphrase and a stored random salt. |
| Salt | A public random value used by the KDF so equal passphrases do not derive equal keys across vaults. |
| AEAD | Authenticated encryption with associated data. It protects ciphertext confidentiality and integrity and authenticates bound metadata. |
| Nonce | A per-encryption random value required by the selected AEAD algorithm. |
| Ciphertext | Encrypted vault payload plus authentication tag. |
| Plaintext | Unencrypted secret data or other sensitive bytes. |
| Unlock | Derive the key and authenticate/decrypt the vault for the current invocation. There is no persistent unlock service in v1. |
| Local-only | Normal v1 operations require no Nullwarden remote service or network call. |
| Client-side encrypted | Encryption/decryption occurs on the user's machine before data is persisted. |
| Zero-knowledge (v1 usage) | No Nullwarden-operated remote service has access to the vault or decryption key. This does not protect secrets from a compromised local endpoint. |
| Child process | A program explicitly launched by the CLI and given selected profile values through its process environment. |
| ICM | Intelligent Context Management: repository routing, scoped engineering stages, working artifacts, and evidence-governed handoffs. |
| Contract | A normative statement of intended behavior. It is not evidence that code implements it. |
| Evidence | A revision-bound observation from code, tests, scans, or reproducible verification. |
| Residual risk | A known risk remaining after the selected controls and verification have been applied. |
