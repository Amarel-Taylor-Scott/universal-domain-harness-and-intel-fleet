---
name: open-cost-trap-auditor
description: Audits small-business software, payroll, bookkeeping, and cloud API pricing against primary pages, verifying exact multi-seat TCO math, hidden SMS/payment/annual-lock cost traps, <= 30-day freshness, and newer_than price diffs.
---

# OpenCostTrapAuditor SaaS TCO, 30-Day Recheck & Renewal Diff Harness (`open-cost-trap-auditor`)

Audits small-business software, payroll, bookkeeping, and cloud API pricing against primary pages, verifying exact multi-seat TCO math, hidden SMS/payment/annual-lock cost traps, <= 30-day freshness, and newer_than price diffs.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-cost-trap-auditor --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`commercial_arithmetic_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-cost-trap-auditor --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Compute exact monthly TCO at realistic team sizes (1, 5, 25 seats) including mandatory add-ons, payment processing surcharges, and annual billing locks.
- Flag any pricing snapshot older than 30 days as stale and record newer_than supersession edges when vendor prices change.
