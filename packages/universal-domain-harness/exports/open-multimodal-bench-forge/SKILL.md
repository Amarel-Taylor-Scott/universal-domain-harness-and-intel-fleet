---
name: open-multimodal-bench-forge
description: Authoring harness for non-text visual, 3D, glTF, game-design, neural-shader, video/audio, and physics-simulation benchmarks where every task is graded mechanically by headless Chromium, mesh, FFmpeg, or numeric invariant probes instead of subjective vibes.
---

# OpenMultimodalBenchForge Harness (`open-multimodal-bench-forge`)

Authoring harness for non-text visual, 3D, glTF, game-design, neural-shader, video/audio, and physics-simulation benchmarks where every task is graded mechanically by headless Chromium, mesh, FFmpeg, or numeric invariant probes instead of subjective vibes.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-multimodal-bench-forge --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`benchmark_suite_audit_probe`, `web_visual_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-multimodal-bench-forge --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Grade every visual, 3D, game, audio, or simulation task with deterministic headless probes (entropy, edge density, dynamic range, triangle/normal/UV manifold checks, LUFS/peak audio, energy drift) rather than uncalibrated LLM judges.
- Include a weak baseline arm and a verified exemplar arm to prove the benchmark actually separates low-quality output from production quality.
