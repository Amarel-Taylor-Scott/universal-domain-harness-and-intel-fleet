---
name: open-threejs
description: Retrieval-first Three.js and WebGL/WebGPU rendering harness pulling breaking changes, MIT iterated exemplars, and CC0 HDRI/PBR assets, verified via headless Chromium visual metrics.
---

# OpenThreeJS Harness (`open-threejs`)

Retrieval-first Three.js and WebGL/WebGPU rendering harness pulling breaking changes, MIT iterated exemplars, and CC0 HDRI/PBR assets, verified via headless Chromium visual metrics.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-threejs --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`web_visual_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-threejs --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Check Intel first for Three.js breaking changes (such as HDRLoader replacing RGBELoader, PCFShadowMap, and OutputPass with ACESFilmicToneMapping).
- Adopt structural patterns from high-iteration MIT exemplars (procedural normal/roughness maps, instanced geometry, atmospheric depth, contact shadows, calibrated bloom threshold >= 1.5).
- Keep every render, camera, material, and post-processing parameter inside a declarative render_grid.json.
- Never ship before headless Chromium renders confirm 0 console/page errors, proper sRGB color maps, no bloom washout, and verified visual entropy, edge density, and dynamic range.
