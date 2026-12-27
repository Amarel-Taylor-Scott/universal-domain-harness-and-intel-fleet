---
name: open-energy-climate-sim
description: Empirical energy grid, solar/LFP battery storage, microgrid, and climate modeling harness backed by NREL ATB, EIA Open Data, OpenEMS, and Open-Meteo irradiance feeds with conservation and sensitivity verification.
---

# OpenEnergyClimateSim Harness (`open-energy-climate-sim`)

Empirical energy grid, solar/LFP battery storage, microgrid, and climate modeling harness backed by NREL ATB, EIA Open Data, OpenEMS, and Open-Meteo irradiance feeds with conservation and sensitivity verification.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-energy-climate-sim --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`numeric_kernel_probe`, `evidence_integrity_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-energy-climate-sim --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Cite primary empirical baselines (NREL ATB, EIA Open Data, Open-Meteo) with exact edition year and distinguish recorded measurements from modeled projections.
- Verify battery state-of-charge conservation, power balance invariants, and sensitivity bounds across conservative, moderate, and advanced cost cases.
