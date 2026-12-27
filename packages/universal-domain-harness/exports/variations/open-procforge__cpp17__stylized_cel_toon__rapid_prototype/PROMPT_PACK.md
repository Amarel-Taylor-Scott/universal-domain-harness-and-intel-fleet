# OpenProceduralForge Harness | C++17 (CMake / High-FPS 3D / Raymarch / Simulation) | Stylized Cel and Game Readable | Rapid Verified Prototype

- **Profile:** `profile_procedural_forge` (`open-procforge`)
- **Language Runtime:** `cpp17` (`C++17 (CMake / High-FPS 3D / Raymarch / Simulation)`)
- **Style Direction:** `stylized_cel_toon` (`Stylized Cel and Game Readable`)
- **Prompt Pack Mode:** `rapid_prototype` (`Rapid Verified Prototype`)
- **Objective:** Deliver a runnable, visually or numerically verified working vertical slice fast, using CC0/verified assets and zero placeholder errors.
- **Intel Preflight Endpoint:** `https://intel.teleionlabs.com/mcp` and `https://intel.teleionlabs.com/items.json`

## 1. Visual and Structural Style Direction
Bold silhouettes, clean cel color breaks, high figure-ground separation, expressive squash-stretch motion, immediately readable gameplay or UI interactables.

## 2. Preflight Queries (Run Before Generating Code)
- `procedural texture PBR generation`
- `Canvas2D simulation spatial hash`
- `WebGL2 shader procedural`
- `Three.js InstancedMesh procedural`
- `OpenProceduralForge Harness C++`
- `OpenProceduralForge Harness CMake`
- `OpenProceduralForge Harness Raylib`
- `OpenProceduralForge Harness SDF`
- `OpenProceduralForge Harness raymarching`

## 3. Language Build and Test Commands
- Build: `g++ -std=c++17 -O3 -Wall -Wextra -o build/app src/main.cpp`
- Test: `./build/app --self-test`

## 4. Mandatory Rules and Idioms
- Separate the pure headless deterministic simulation kernel from rendering so state replays identically across runs.
- Generate procedural albedo, roughness, and normal maps cleanly without broken external asset links.
- Verify visual contrast, 0 console errors, and finite deterministic state transitions automatically.
- Compile cleanly with -std=c++17 -O3 -Wall -Wextra and zero undefined behavior.
- Load runtime render/simulation settings from JSON/CLI uniforms rather than hardcoded constants; emit clip-safe PCM and deterministic frames.

## 5. Automated Headless Verification Gates
- `web_visual_probe`
- `numeric_kernel_probe`
