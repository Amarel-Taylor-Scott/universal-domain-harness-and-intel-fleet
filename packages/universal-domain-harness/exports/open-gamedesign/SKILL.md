---
name: open-gamedesign
description: Multi-engine game design and prototyping harness (Godot, Babylon.js, PixiJS, Phaser, Bevy, Three.js) enforcing deterministic seeded reachability, game-feel telemetry, Web Audio synthesis, and zero runtime errors.
---

# OpenGameDesign Harness (`open-gamedesign`)

Multi-engine game design and prototyping harness (Godot, Babylon.js, PixiJS, Phaser, Bevy, Three.js) enforcing deterministic seeded reachability, game-feel telemetry, Web Audio synthesis, and zero runtime errors.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-gamedesign --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`state_graph_probe`, `web_visual_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-gamedesign --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Query Intel first for engine version changes (PixiJS v8 async app.init, Babylon 9 PBR/HDR, Godot 4 CharacterBody3D, Bevy ECS).
- Use a deterministic seeded PRNG (such as Mulberry32) and verify 100 percent map/room reachability via BFS across multiple seeds.
- Include tactile game feel hooks (trauma-squared camera shake, hitstop frames, squash-and-stretch, hit-flash, particle bursts, and procedural Web Audio SFX).
- Keep every balance, spawn, timing, and feel parameter inside a declarative game_grid.json.
