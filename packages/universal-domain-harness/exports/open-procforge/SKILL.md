---
name: open-procforge
description: Grid-governed procedural 2D/3D sandbox, surface/PBR generator, and 2-bone IK animation harness with headless deterministic kernels and visual verification.
---

# OpenProceduralForge Harness (`open-procforge`)

Grid-governed procedural 2D/3D sandbox, surface/PBR generator, and 2-bone IK animation harness with headless deterministic kernels and visual verification.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-procforge --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`web_visual_probe`, `numeric_kernel_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-procforge --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Separate the pure headless deterministic simulation kernel from rendering so state replays identically across runs.
- Generate procedural albedo, roughness, and normal maps cleanly without broken external asset links.
- Verify visual contrast, 0 console errors, and finite deterministic state transitions automatically.
