---
name: open-video-to-threejs
description: Analyzes reference videos for palette, lighting direction, motion/camera trajectory, and depth relief, then compiles both a zero-CDN interactive WebGL2 single-file HTML recreation and a drop-in Three.js r188 ES module loading the reconstructed glTF with ACES tone mapping and OrbitControls, verified live in headless Chromium.
---

# OpenVideoToThreeJS Interactive WebGL2 & Three.js Scene Recreation Harness (`open-video-to-threejs`)

Analyzes reference videos for palette, lighting direction, motion/camera trajectory, and depth relief, then compiles both a zero-CDN interactive WebGL2 single-file HTML recreation and a drop-in Three.js r188 ES module loading the reconstructed glTF with ACES tone mapping and OrbitControls, verified live in headless Chromium.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-video-to-threejs --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`media_to_spatial_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-video-to-threejs --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Drive scene palette, key-light direction, camera orbit drift, and mesh relief directly from measured source-video keyframes rather than generic templates.
- Verify the interactive WebGL2/Three.js recreation in headless Chromium with zero console/page errors and visual side-by-side contact-sheet checks.
