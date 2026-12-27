---
name: open-unit-economics-auditor
description: Financial modeling and SaaS/AI-ops unit-economics harness verifying exact LTV = (ARPU * GrossMargin) / Churn, CAC payback months, LTV:CAC floors (>= 3.0), and inference/cloud burn ceilings with zero spreadsheet-formula drift.
---

# OpenUnitEconomicsAuditor Deterministic CAC, LTV, Payback & Burn Harness (`open-unit-economics-auditor`)

Financial modeling and SaaS/AI-ops unit-economics harness verifying exact LTV = (ARPU * GrossMargin) / Churn, CAC payback months, LTV:CAC floors (>= 3.0), and inference/cloud burn ceilings with zero spreadsheet-formula drift.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-unit-economics-auditor --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`commercial_arithmetic_probe`, `numeric_kernel_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-unit-economics-auditor --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Label every assumption recorded, benchmark, or modeled and verify LTV and payback equations mechanically.
- Flag any model where LTV:CAC drops below floor or gross margin omits compute/API variable costs.
