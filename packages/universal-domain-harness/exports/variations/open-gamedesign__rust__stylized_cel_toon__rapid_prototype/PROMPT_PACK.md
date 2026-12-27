# OpenGameDesign Harness | Rust (Cargo / Bevy / Rapier / Polars / WASM) | Stylized Cel and Game Readable | Rapid Verified Prototype

- **Profile:** `profile_interactive_games` (`open-gamedesign`)
- **Language Runtime:** `rust` (`Rust (Cargo / Bevy / Rapier / Polars / WASM)`)
- **Style Direction:** `stylized_cel_toon` (`Stylized Cel and Game Readable`)
- **Prompt Pack Mode:** `rapid_prototype` (`Rapid Verified Prototype`)
- **Objective:** Deliver a runnable, visually or numerically verified working vertical slice fast, using CC0/verified assets and zero placeholder errors.
- **Intel Preflight Endpoint:** `https://intel.teleionlabs.com/mcp` and `https://intel.teleionlabs.com/items.json`

## 1. Visual and Structural Style Direction
Bold silhouettes, clean cel color breaks, high figure-ground separation, expressive squash-stretch motion, immediately readable gameplay or UI interactables.

## 2. Preflight Queries (Run Before Generating Code)
- `procedural generation game design`
- `game feel hitstop screen shake`
- `Babylon PBRMaterial`
- `PixiJS Godot Bevy`
- `OpenGameDesign Harness Rust`
- `OpenGameDesign Harness crates.io`
- `OpenGameDesign Harness Bevy`
- `OpenGameDesign Harness Rapier`
- `OpenGameDesign Harness Polars`

## 3. Language Build and Test Commands
- Build: `cargo build --release`
- Test: `cargo test`

## 4. Mandatory Rules and Idioms
- Query Intel first for engine version changes (PixiJS v8 async app.init, Babylon 9 PBR/HDR, Godot 4 CharacterBody3D, Bevy ECS).
- Use a deterministic seeded PRNG (such as Mulberry32) and verify 100 percent map/room reachability via BFS across multiple seeds.
- Include tactile game feel hooks (trauma-squared camera shake, hitstop frames, squash-and-stretch, hit-flash, particle bursts, and procedural Web Audio SFX).
- Keep every balance, spawn, timing, and feel parameter inside a declarative game_grid.json.
- Use zero unsafe blocks unless strictly required and audited; enforce clippy clean builds.
- Deserialize every tunable threshold and parameter bound from serde JSON grids with explicit clamping.

## 5. Automated Headless Verification Gates
- `state_graph_probe`
- `web_visual_probe`
