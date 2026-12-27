---
name: open-spatial-splat-studio
description: Orchestrates video-to-Gaussian-Splatting (.ply/.splat/.spz) capture, camera pose calibration, pruning/compression, and real-time browser playback via GaussianSplats3D, PlayCanvas SuperSplat, and Brush WebGPU viewers.
---

# OpenSpatialSplatStudio 3D/4D Gaussian Splatting & Interactive World Harness (`open-spatial-splat-studio`)

Orchestrates video-to-Gaussian-Splatting (.ply/.splat/.spz) capture, camera pose calibration, pruning/compression, and real-time browser playback via GaussianSplats3D, PlayCanvas SuperSplat, and Brush WebGPU viewers.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-spatial-splat-studio --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`media_to_spatial_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-spatial-splat-studio --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Preserve camera intrinsics, blur-filtered keyframes, and coordinate handedness (Y-up meters) across COLMAP, Splatfacto, and browser viewers.
- Always ship a deterministic lightweight glTF + WebGL2 preview fallback alongside high-density Gaussian Splat recipes.
