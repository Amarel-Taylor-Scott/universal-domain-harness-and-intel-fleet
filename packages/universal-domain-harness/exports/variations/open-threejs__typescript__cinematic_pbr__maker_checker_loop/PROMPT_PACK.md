# OpenThreeJS Harness | TypeScript / ESM (Node / WebGL / Remotion) | Cinematic PBR | Adversarial Maker != Checker Loop

- **Profile:** `profile_realtime_webgl` (`open-threejs`)
- **Language Runtime:** `typescript` (`TypeScript / ESM (Node / WebGL / Remotion)`)
- **Style Direction:** `cinematic_pbr` (`Cinematic PBR`)
- **Prompt Pack Mode:** `maker_checker_loop` (`Adversarial Maker != Checker Loop`)
- **Objective:** Split work cleanly into a Builder role (writes code/assets from exemplar + grid) and an independent Verifier role (runs headless probes and forces fixes until every check passes).
- **Intel Preflight Endpoint:** `https://intel.teleionlabs.com/mcp` and `https://intel.teleionlabs.com/items.json`

## 1. Visual and Structural Style Direction
ACESFilmic tone mapping, physically calibrated HDRI IBL, layered roughness/normal/clearcoat PBR materials, soft directional key shadows, atmospheric depth, restrained bloom.

## 2. Preflight Queries (Run Before Generating Code)
- `Three.js render studies`
- `single HTML visual Three.js`
- `Poly Haven CC0 HDRI`
- `three gpu pathtracer`
- `OpenThreeJS Harness npm`
- `OpenThreeJS Harness TypeScript`
- `OpenThreeJS Harness Three.js`
- `OpenThreeJS Harness Babylon`
- `OpenThreeJS Harness PixiJS`

## 3. Language Build and Test Commands
- Build: `npx tsc --noEmit`
- Test: `node --test`

## 4. Mandatory Rules and Idioms
- Check Intel first for Three.js breaking changes (such as HDRLoader replacing RGBELoader, PCFShadowMap, and OutputPass with ACESFilmicToneMapping).
- Adopt structural patterns from high-iteration MIT exemplars (procedural normal/roughness maps, instanced geometry, atmospheric depth, contact shadows, calibrated bloom threshold >= 1.5).
- Keep every render, camera, material, and post-processing parameter inside a declarative render_grid.json.
- Never ship before headless Chromium renders confirm 0 console/page errors, proper sRGB color maps, no bloom washout, and verified visual entropy, edge density, and dynamic range.
- Use strict ESM imports pinned to verified package versions from Intel preflight.
- Load every visual, physics, and timing parameter from a declarative JSON settings grid.

## 5. Automated Headless Verification Gates
- `web_visual_probe`
- `policy_and_code_probe`
