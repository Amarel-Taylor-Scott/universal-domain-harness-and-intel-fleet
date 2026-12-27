---
name: open-anomaly-audit
description: Deterministic statistical and accounting anomaly screening harness over public contracts, grants, checkbooks, and ledgers using Benford's Law, split-threshold clustering, and duplicate detection.
---

# OpenAnomalyAudit Harness (`open-anomaly-audit`)

Deterministic statistical and accounting anomaly screening harness over public contracts, grants, checkbooks, and ledgers using Benford's Law, split-threshold clustering, and duplicate detection.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-anomaly-audit --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`statistical_anomaly_probe`, `evidence_integrity_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-anomaly-audit --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Run purely reproducible mathematical checks (Benford first-digit MAD, split-purchase clustering below bid ceilings, duplicate vendor-amount-date collisions).
- Explicitly label every flagged anomaly a statistical investigative lead, not proof of wrongdoing.
- Cite exact public dataset IDs and capture dates on every finding and tag every number recorded or modeled.
