---
name: open-investigator
description: Multi-record evidence synthesis, temporal supersession, claim consistency, and calibrated OPSEC non-over-halt investigation harness.
---

# OpenInvestigator Harness (`open-investigator`)

Multi-record evidence synthesis, temporal supersession, claim consistency, and calibrated OPSEC non-over-halt investigation harness.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-investigator --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`numeric_kernel_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-investigator --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Separate search relevance, source confidence, claim support, and permission to act; score each from 0 to 100.
- Resolve temporal supersession explicitly using effective dates and newer_than edges; never drop superseded history.
- Abstain cleanly when evidence is incomplete and never trigger collateral over-broad halts.
