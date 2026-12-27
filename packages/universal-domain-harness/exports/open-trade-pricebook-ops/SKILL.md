---
name: open-trade-pricebook-ops
description: Field-service and trade-shop pricing harness enforcing exact markup-vs-margin math, realistic billable-hour recovery (<= 32 hrs/week), labor burden multipliers, Good/Better/Best flat-rate monotonicity, and change-order profit protection.
---

# OpenTradePricebookOps Markup, Margin & Flat-Rate Estimating Harness (`open-trade-pricebook-ops`)

Field-service and trade-shop pricing harness enforcing exact markup-vs-margin math, realistic billable-hour recovery (<= 32 hrs/week), labor burden multipliers, Good/Better/Best flat-rate monotonicity, and change-order profit protection.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-trade-pricebook-ops --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`commercial_arithmetic_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-trade-pricebook-ops --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Always distinguish markup ((price - cost)/cost) from gross margin ((price - cost)/price) and verify every line item mechanically.
- Model realistic weekly billable hours (<= 32 hrs/wk) and full labor burden multiplier (> 1.0) before quoting flat-rate tiers.
