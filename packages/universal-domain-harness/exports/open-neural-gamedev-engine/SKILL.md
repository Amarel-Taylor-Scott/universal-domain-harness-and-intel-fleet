---
name: open-neural-gamedev-engine
description: Specialized harness for neural shaders (NVIDIA NTC, Slang cooperative vectors, SIREN/MLP pixel shaders), weight-space LoRA physical texture editing, small specialist game models (MicroShaderNet, WeightEditTextureNet, AdaptiveDirectorNet), and continuously adaptive AI game engines (deterministic ECS + fast-weight TTT/PACER adaptation).
---

# OpenNeuralGameDev & Weight-Space Shader Harness (`open-neural-gamedev-engine`)

Specialized harness for neural shaders (NVIDIA NTC, Slang cooperative vectors, SIREN/MLP pixel shaders), weight-space LoRA physical texture editing, small specialist game models (MicroShaderNet, WeightEditTextureNet, AdaptiveDirectorNet), and continuously adaptive AI game engines (deterministic ECS + fast-weight TTT/PACER adaptation).

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-neural-gamedev-engine --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`web_visual_probe`, `numeric_kernel_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-neural-gamedev-engine --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Pair neural adaptation (LoRA texture weights, fast-weight TTT directors, neural BRDF decoders) with deterministic physics/ECS guardrails so gameplay never suffers silent drift.
- Measure exact parameter count, VRAM savings vs BC7/ASTC, frame time (ms), and perceptual fidelity against reference renders.
- Keep every model weight delta, shader uniform bound, and adaptation learning rate declared inside a bounded NodeGrid.
