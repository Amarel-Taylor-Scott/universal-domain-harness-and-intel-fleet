---
name: open-claude-3d-builder
description: Retrieval-first AI 3D construction harness spanning Blender MCP, parametric Code-CAD (build123d, CadQuery, OpenSCAD), OpenBIM (IfcOpenShell/Bonsai), Gaussian Splatting (SuperSplat), and interactive Three.js/WebGPU browser viewers with headless mesh + visual verification.
---

# OpenClaude3DBuilder Harness (`open-claude-3d-builder`)

Retrieval-first AI 3D construction harness spanning Blender MCP, parametric Code-CAD (build123d, CadQuery, OpenSCAD), OpenBIM (IfcOpenShell/Bonsai), Gaussian Splatting (SuperSplat), and interactive Three.js/WebGPU browser viewers with headless mesh + visual verification.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-claude-3d-builder --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`web_visual_probe`, `mesh_asset_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-claude-3d-builder --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Retrieve official engine examples, Blender/OpenSCAD MCP patterns, and real PBR/CC0 asset recipes from Intel before authoring geometry.
- Emit both a visually verifiable interactive 3D canvas and a real manifold glTF/GLB or parametric CAD artifact with unit-accurate dimensions, normals, and UVs.
- Fail closed on console errors, flat low-entropy renders, zero-scale bounding boxes, or non-PBR placeholder primitives.
