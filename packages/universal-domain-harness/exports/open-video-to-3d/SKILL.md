---
name: open-video-to-3d
description: Converts source videos into verified 3D geometry: extracts keyframes, color palettes, lighting vectors, camera drift, and multi-frame depth relief to compile real standalone glTF 2.0 PBR meshes locally ($0) while emitting reproducible Tier 2/3 VGGT, DUSt3R, Depth Anything V2, COLMAP, and Nerfstudio upgrade recipes.
---

# OpenVideoTo3D Multi-View Keyframe, Depth Relief & glTF/3DGS Reconstruction Harness (`open-video-to-3d`)

Converts source videos into verified 3D geometry: extracts keyframes, color palettes, lighting vectors, camera drift, and multi-frame depth relief to compile real standalone glTF 2.0 PBR meshes locally ($0) while emitting reproducible Tier 2/3 VGGT, DUSt3R, Depth Anything V2, COLMAP, and Nerfstudio upgrade recipes.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-video-to-3d --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`media_to_spatial_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-video-to-3d --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Always validate every reconstructed glTF/GLB asset with mesh_asset_probe for valid indices, surface normals, UV coordinates, and real-world metric bounds.
- Record exact source-video metadata, keyframe count, dominant palette, and camera drift alongside any neural Tier 2/3 reconstruction commands.
