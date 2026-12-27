---
name: open-cryptography-auth-auditor
description: Static security policy harness auditing code and auth designs to mechanically fail closed on JWT alg:none, MD5/SHA1 password hashes, ECB cipher mode, disabled TLS verification, and wildcard CORS with credentials.
---

# OpenCryptographyAuthAuditor JWT, TLS, Cipher & Auth-Hygiene Harness (`open-cryptography-auth-auditor`)

Static security policy harness auditing code and auth designs to mechanically fail closed on JWT alg:none, MD5/SHA1 password hashes, ECB cipher mode, disabled TLS verification, and wildcard CORS with credentials.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-cryptography-auth-auditor --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`query_plan_and_crypto_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-cryptography-auth-auditor --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Reject MD5/SHA1 for password hashing, ECB cipher modes, JWT alg:none, verify=False TLS flags, and wildcard credentialed CORS.
- Require modern AEAD/KDF primitives (AES-GCM, ChaCha20-Poly1305, Argon2id, Ed25519) with zero hardcoded secrets.
