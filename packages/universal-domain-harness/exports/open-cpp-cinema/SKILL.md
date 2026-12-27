---
name: open-cpp-cinema
description: Procedural C++17 3D cinema and SDF raymarching film harness generating HD multi-shot reels with Frame-0 hooks, crossfades, and clip-safe PCM audio.
---

# OpenCinemaC++ Harness (`open-cpp-cinema`)

Procedural C++17 3D cinema and SDF raymarching film harness generating HD multi-shot reels with Frame-0 hooks, crossfades, and clip-safe PCM audio.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-cpp-cinema --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`media_stream_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-cpp-cinema --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Keep every shot duration, camera velocity, tempo, hue shift, and exposure parameter in a declarative film_grid.json.
- Open every film on a strong Frame-0 visual hook with zero black lead-in frames.
- Synthesize deterministic clip-safe PCM audio (peak <= -0.3 dBFS) and verify stream/motion metrics via media_stream_probe.
