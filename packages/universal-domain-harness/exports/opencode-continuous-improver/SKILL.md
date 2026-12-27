---
name: opencode-continuous-improver
description: OpenCode-forked persistent iterative improver (surface-polisher & continuous-improver agents + MCP bridge + git checkpoint/rollback daemon) that takes any low-poly 3D game, shader, or codebase and continuously upgrades polygons, PBR/neural textures, lighting, audio, and gameplay ideas across measured passes.
---

# OpenCode Continuous Surface, Polygon, Texture & Game Improver (`opencode-continuous-improver`)

OpenCode-forked persistent iterative improver (surface-polisher & continuous-improver agents + MCP bridge + git checkpoint/rollback daemon) that takes any low-poly 3D game, shader, or codebase and continuously upgrades polygons, PBR/neural textures, lighting, audio, and gameplay ideas across measured passes.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile opencode-continuous-improver --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`web_visual_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile opencode-continuous-improver --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Execute one focused improvement track per pass (polygons -> PBR/neural textures -> lighting/atmosphere -> motion/audio -> gameplay ideas).
- Commit only monotonic visual/metric improvements with zero console errors; automatically roll back any regression and log the lesson in SQLite WAL.
- Run via OpenCode forked overlay (.opencode/opencode.jsonc + surface-polisher agent + universal-domain-harness MCP).
