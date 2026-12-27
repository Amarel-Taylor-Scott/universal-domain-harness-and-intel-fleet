---
name: open-migrant-labor
description: Public-record migrant work, recruitment fee, and labor-compliance investigation harness cross-linking DOL OFLC, WHD, OSHA, and CBP public disclosures.
---

# OpenMigrantLabor Harness (`open-migrant-labor`)

Public-record migrant work, recruitment fee, and labor-compliance investigation harness cross-linking DOL OFLC, WHD, OSHA, and CBP public disclosures.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-migrant-labor --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`evidence_integrity_probe`, `numeric_kernel_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-migrant-labor --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Use only official public enforcement and disclosure datasets; keep worker intake notes strictly local (lives: private) with zero PII sent out.
- Label every entity overlap or anomaly strictly as an investigative lead, not proof of wrongdoing.
- Never equate a single keyword hit with a legal conclusion; preserve worker agency and jurisdiction limits.
