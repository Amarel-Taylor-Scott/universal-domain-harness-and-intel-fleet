---
name: open-orgclone
description: Realistic multi-industry Org Brain generator, tenant-isolation verifier, and day-1 company emulation harness.
---

# OpenOrgClone Harness (`open-orgclone`)

Realistic multi-industry Org Brain generator, tenant-isolation verifier, and day-1 company emulation harness.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-orgclone --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`policy_and_code_probe`, `numeric_kernel_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-orgclone --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Keep simulated or emulated companies strictly labeled as test fixtures; never count synthetic clones as live customers.
- Enforce strict tenant scope isolation so zero records, counts, or vectors cross between companies.
- Measure real day-1 task completion and conflict resolution across realistic industry scenarios.
