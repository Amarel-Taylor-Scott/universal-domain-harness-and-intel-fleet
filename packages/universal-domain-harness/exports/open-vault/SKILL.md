---
name: open-vault
description: Pure-stdlib PII-firewalled archive indexing, SHA-256 deduplication, and triple-verified storage sync harness.
---

# OpenVaultAtlas Harness (`open-vault`)

Pure-stdlib PII-firewalled archive indexing, SHA-256 deduplication, and triple-verified storage sync harness.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-vault --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`policy_and_code_probe`, `numeric_kernel_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-vault --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Never delete source files without triple verification (MD5/SHA-256, remote size parity, and active-writer check).
- Firewall private PII strictly to local pointers (lives: private) and never upload sensitive raw bytes to public surfaces.
- Keep every chunk size, retry curve, and disk-headroom ceiling in a declarative vault_grid.json.
