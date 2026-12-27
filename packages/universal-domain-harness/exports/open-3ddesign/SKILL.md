---
name: open-3ddesign
description: 3D modeling, PBR material, and engine-export harness (Blender, glTF/GLB, CAD) enforcing real-world scale, triangle budgets, normals, UVs, PBR textures, and collision proxy checks.
---

# Open3DDesign Harness (`open-3ddesign`)

3D modeling, PBR material, and engine-export harness (Blender, glTF/GLB, CAD) enforcing real-world scale, triangle budgets, normals, UVs, PBR textures, and collision proxy checks.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-3ddesign --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`mesh_asset_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-3ddesign --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Model at real-world metric scale with clean object pivots and applied transforms.
- Verify manifold topology, normals, UVs, PBR material bindings, and triangle budgets before export.
- Separate visual hero meshes from simplified collision proxies and LOD tiers.
- Store material roughness, IOR, scale, and LOD targets in a declarative asset_grid.json.
