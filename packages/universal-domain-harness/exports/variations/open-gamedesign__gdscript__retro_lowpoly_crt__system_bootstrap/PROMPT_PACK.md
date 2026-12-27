# OpenGameDesign Harness | Godot 4 GDScript (3D/2D Games & Procedural Levels) | Retro Low-Poly and CRT | Full System Bootstrap Pack

- **Profile:** `profile_interactive_games` (`open-gamedesign`)
- **Language Runtime:** `gdscript` (`Godot 4 GDScript (3D/2D Games & Procedural Levels)`)
- **Style Direction:** `retro_lowpoly_crt` (`Retro Low-Poly and CRT`)
- **Prompt Pack Mode:** `system_bootstrap` (`Full System Bootstrap Pack`)
- **Objective:** Establish complete repository rules, Intel preflight steps, declarative grid layout, headless verification loop, and writeback standards for an entire project.
- **Intel Preflight Endpoint:** `https://intel.teleionlabs.com/mcp` and `https://intel.teleionlabs.com/items.json`

## 1. Visual and Structural Style Direction
Deliberate texel/vertex discipline, constrained nostalgic color palette, subtle scanline/grain presentation, crisp geometric silhouettes.

## 2. Preflight Queries (Run Before Generating Code)
- `procedural generation game design`
- `game feel hitstop screen shake`
- `Babylon PBRMaterial`
- `PixiJS Godot Bevy`
- `OpenGameDesign Harness Godot 4`
- `OpenGameDesign Harness GDScript`
- `OpenGameDesign Harness CharacterBody3D`
- `OpenGameDesign Harness GLB`
- `OpenGameDesign Harness GPUParticles3D`

## 3. Language Build and Test Commands
- Build: `godot --headless --check-only --script src/main.gd`
- Test: `godot --headless --script tests/run_tests.gd`

## 4. Mandatory Rules and Idioms
- Query Intel first for engine version changes (PixiJS v8 async app.init, Babylon 9 PBR/HDR, Godot 4 CharacterBody3D, Bevy ECS).
- Use a deterministic seeded PRNG (such as Mulberry32) and verify 100 percent map/room reachability via BFS across multiple seeds.
- Include tactile game feel hooks (trauma-squared camera shake, hitstop frames, squash-and-stretch, hit-flash, particle bursts, and procedural Web Audio SFX).
- Keep every balance, spawn, timing, and feel parameter inside a declarative game_grid.json.
- Use Godot 4 typed GDScript with RandomNumberGenerator explicit seeds and BFS reachability checks.
- Keep movement, camera trauma, hitstop, and lighting settings in a JSON resource grid.

## 5. Automated Headless Verification Gates
- `state_graph_probe`
- `web_visual_probe`
