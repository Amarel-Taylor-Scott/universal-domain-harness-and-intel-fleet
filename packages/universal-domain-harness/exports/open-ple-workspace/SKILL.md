---
name: open-ple-workspace
description: Strictly private local long-horizon engineering and benchmark harness enforcing NodeGrid admission/sparse-threshold/verified-delivery gates, Maker != Checker audit, and blind-verifier firewall (never reads hidden verifier or test folders; never uploads private competition data to public Intel).
---

# OpenPLE Long-Horizon Engineering Harness (`open-ple-workspace`)

Strictly private local long-horizon engineering and benchmark harness enforcing NodeGrid admission/sparse-threshold/verified-delivery gates, Maker != Checker audit, and blind-verifier firewall (never reads hidden verifier or test folders; never uploads private competition data to public Intel).

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-ple-workspace --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`policy_and_code_probe`, `numeric_kernel_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-ple-workspace --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Never read hidden benchmark verifier or held-out test directories; maintain an airtight blind evaluation firewall.
- Keep all competition workspaces and task data strictly local and private (allow_public_intel: false; zero leakage into public Intel or SaaS corpora).
- Enforce zero hardcoded thresholds via declarative NodeGrids, deterministic replay receipts, and independent Maker != Checker verification before promoting any delivery.
