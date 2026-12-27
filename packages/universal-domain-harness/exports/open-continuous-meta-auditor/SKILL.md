---
name: open-continuous-meta-auditor
description: Continuously audits spider fleets, OpenCode improver win/rollback ratios, multi-DB health, rule receipts, and NodeGrid boundary saturation, recommending and applying safe bounded self-adjustments.
---

# OpenContinuousMetaAuditor Self-Improving Fleet & Grid Optimizer (`open-continuous-meta-auditor`)

Continuously audits spider fleets, OpenCode improver win/rollback ratios, multi-DB health, rule receipts, and NodeGrid boundary saturation, recommending and applying safe bounded self-adjustments.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-continuous-meta-auditor --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`database_and_governance_probe`, `relation_directory_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-continuous-meta-auditor --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Base every self-adjustment on recorded outside-world acceptance rates, rollback history, and DB latency measurements rather than guesswork.
- Never relax constitutional safety floors or delete historical audit logs during optimization.
