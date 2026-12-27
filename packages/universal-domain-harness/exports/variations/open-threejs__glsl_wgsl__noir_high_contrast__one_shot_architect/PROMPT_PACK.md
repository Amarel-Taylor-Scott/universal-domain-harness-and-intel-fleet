# OpenThreeJS Harness | GLSL WebGL2 / WGSL WebGPU Shaders | Noir High Contrast | One-Shot Architect Kickoff

- **Profile:** `profile_realtime_webgl` (`open-threejs`)
- **Language Runtime:** `glsl_wgsl` (`GLSL WebGL2 / WGSL WebGPU Shaders`)
- **Style Direction:** `noir_high_contrast` (`Noir High Contrast`)
- **Prompt Pack Mode:** `one_shot_architect` (`One-Shot Architect Kickoff`)
- **Objective:** Start at iteration 10 in one turn by fusing Intel breaking changes, top iterated exemplars, style direction, language idioms, and automated pass/fail verification.
- **Intel Preflight Endpoint:** `https://intel.teleionlabs.com/mcp` and `https://intel.teleionlabs.com/items.json`

## 1. Visual and Structural Style Direction
Dramatic key-to-fill lighting ratios, wet specular surface reflections, silhouette rim lighting, moody limited-color accents.

## 2. Preflight Queries (Run Before Generating Code)
- `Three.js render studies`
- `single HTML visual Three.js`
- `Poly Haven CC0 HDRI`
- `three gpu pathtracer`
- `OpenThreeJS Harness WebGL2`
- `OpenThreeJS Harness WGSL`
- `OpenThreeJS Harness WebGPU`
- `OpenThreeJS Harness GLSL`
- `OpenThreeJS Harness fragment shader`

## 3. Language Build and Test Commands
- Build: `glslangValidator src/shader.frag`
- Test: `headless Chromium shader compile check (0 console errors)`

## 4. Mandatory Rules and Idioms
- Check Intel first for Three.js breaking changes (such as HDRLoader replacing RGBELoader, PCFShadowMap, and OutputPass with ACESFilmicToneMapping).
- Adopt structural patterns from high-iteration MIT exemplars (procedural normal/roughness maps, instanced geometry, atmospheric depth, contact shadows, calibrated bloom threshold >= 1.5).
- Keep every render, camera, material, and post-processing parameter inside a declarative render_grid.json.
- Never ship before headless Chromium renders confirm 0 console/page errors, proper sRGB color maps, no bloom washout, and verified visual entropy, edge density, and dynamic range.
- Pass all time, exposure, roughness, palette, and frequency controls as uniforms driven by a declarative settings grid.
- Verify zero shader compilation warnings/errors and check visual entropy and highlight clipping in headless Chromium.

## 5. Automated Headless Verification Gates
- `web_visual_probe`
- `policy_and_code_probe`
