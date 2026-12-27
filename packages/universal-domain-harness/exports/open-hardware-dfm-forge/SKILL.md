---
name: open-hardware-dfm-forge
description: Parametric hardware, 3D-printing/CNC DFM, and PCB engineering harness (OpenSCAD, CadQuery, build123d, KiCad) mechanically verifying watertight manifold STL edges, positive outward volume, build-plate tolerances, wall thickness, and zero ERC/DRC violations.
---

# OpenHardwareDFMForge Watertight CAD, PCB ERC/DRC & Embedded Forge Harness (`open-hardware-dfm-forge`)

Parametric hardware, 3D-printing/CNC DFM, and PCB engineering harness (OpenSCAD, CadQuery, build123d, KiCad) mechanically verifying watertight manifold STL edges, positive outward volume, build-plate tolerances, wall thickness, and zero ERC/DRC violations.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-hardware-dfm-forge --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`skeletal_and_dfm_asset_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-hardware-dfm-forge --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Verify every STL export is strictly watertight (every directed edge paired with its reverse twin) with positive outward volume and safe wall thickness.
- Require zero KiCad ERC and DRC violations and primary-source BOM part numbers before manufacturing sign-off.
