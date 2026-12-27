# OpenCinemaC++ Harness | C++17 (CMake / High-FPS 3D / Raymarch / Simulation) | Cinematic PBR | Adversarial Maker != Checker Loop

- **Profile:** `profile_cpp_cinema` (`open-cpp-cinema`)
- **Language Runtime:** `cpp17` (`C++17 (CMake / High-FPS 3D / Raymarch / Simulation)`)
- **Style Direction:** `cinematic_pbr` (`Cinematic PBR`)
- **Prompt Pack Mode:** `maker_checker_loop` (`Adversarial Maker != Checker Loop`)
- **Objective:** Split work cleanly into a Builder role (writes code/assets from exemplar + grid) and an independent Verifier role (runs headless probes and forces fixes until every check passes).
- **Intel Preflight Endpoint:** `https://intel.teleionlabs.com/mcp` and `https://intel.teleionlabs.com/items.json`

## 1. Visual and Structural Style Direction
ACESFilmic tone mapping, physically calibrated HDRI IBL, layered roughness/normal/clearcoat PBR materials, soft directional key shadows, atmospheric depth, restrained bloom.

## 2. Preflight Queries (Run Before Generating Code)
- `C++ 3D procedural shaders raymarching`
- `FFmpeg audio loudness normalization`
- `Raylib C++ rendering`
- `animation timing curves`
- `OpenCinemaC++ Harness C++`
- `OpenCinemaC++ Harness CMake`
- `OpenCinemaC++ Harness Raylib`
- `OpenCinemaC++ Harness SDF`
- `OpenCinemaC++ Harness raymarching`

## 3. Language Build and Test Commands
- Build: `g++ -std=c++17 -O3 -Wall -Wextra -o build/app src/main.cpp`
- Test: `./build/app --self-test`

## 4. Mandatory Rules and Idioms
- Keep every shot duration, camera velocity, tempo, hue shift, and exposure parameter in a declarative film_grid.json.
- Open every film on a strong Frame-0 visual hook with zero black lead-in frames.
- Synthesize deterministic clip-safe PCM audio (peak <= -0.3 dBFS) and verify stream/motion metrics via media_stream_probe.
- Compile cleanly with -std=c++17 -O3 -Wall -Wextra and zero undefined behavior.
- Load runtime render/simulation settings from JSON/CLI uniforms rather than hardcoded constants; emit clip-safe PCM and deterministic frames.

## 5. Automated Headless Verification Gates
- `media_stream_probe`
- `policy_and_code_probe`
