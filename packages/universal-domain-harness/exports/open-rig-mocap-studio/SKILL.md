---
name: open-rig-mocap-studio
description: Skeletal character rigging, VRM/Mixamo/Godot Skeleton3D retargeting, Blender Rigify/bpy code-rigging, and video motion-capture harness mechanically verifying acyclic bone hierarchies, inverse bind matrices, and normalized skin weights (sum == 1.0).
---

# OpenRigMocapStudio 3D Character Rigging, Retargeting & Mocap Harness (`open-rig-mocap-studio`)

Skeletal character rigging, VRM/Mixamo/Godot Skeleton3D retargeting, Blender Rigify/bpy code-rigging, and video motion-capture harness mechanically verifying acyclic bone hierarchies, inverse bind matrices, and normalized skin weights (sum == 1.0).

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-rig-mocap-studio --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`skeletal_and_dfm_asset_probe`, `mesh_asset_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-rig-mocap-studio --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Guarantee an acyclic bone hierarchy, exact joint-to-inverseBindMatrices parity, and normalized vertex skin weights summing to 1.0 within 0.02.
- Keep humanoid bone naming aligned with glTF/VRM/Mixamo retargeting conventions and verify animation targets mechanically.
