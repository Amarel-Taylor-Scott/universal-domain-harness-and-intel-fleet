---
name: open-municipal-watch
description: County and city open-data harness tracking building permits, health inspections, zoning variances, and local RFP bid thresholds.
---

# OpenMunicipalWatch Harness (`open-municipal-watch`)

County and city open-data harness tracking building permits, health inspections, zoning variances, and local RFP bid thresholds.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-municipal-watch --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`evidence_integrity_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-municipal-watch --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Tag every rule, fee, and inspection rubric with exact city/county jurisdiction, effective date, and primary portal URL.
- Keep municipal schedules declarative and diff-tracked via newer_than supersession.
