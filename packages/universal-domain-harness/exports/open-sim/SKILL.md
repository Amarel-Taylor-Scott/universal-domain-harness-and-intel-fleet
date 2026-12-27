---
name: open-sim
description: Physics, digital-twin, and scientific simulation harness (MuJoCo, Rapier, Taichi, Mesa, WebGL2 CFD/FEA) enforcing empirical parameter sourcing, conservation invariants, finite stability, and deterministic replay.
---

# OpenSimulation Harness (`open-sim`)

Physics, digital-twin, and scientific simulation harness (MuJoCo, Rapier, Taichi, Mesa, WebGL2 CFD/FEA) enforcing empirical parameter sourcing, conservation invariants, finite stability, and deterministic replay.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-sim --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`numeric_kernel_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-sim --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Retrieve empirical physical constants or public measurement feeds first and tag every parameter recorded, benchmark, or modeled.
- Keep every timestep, damping, boundary, and solver parameter in a declarative simulation_grid.json.
- Prove deterministic bit-exact replay across identical seeds, finite non-NaN state trajectories, and conservation invariants within declared drift bounds.
