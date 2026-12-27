---
name: open-gpu-kernel-perf-bench
description: CUDA, Triton, Tinygrad, and WGSL compute-kernel benchmarking harness verifying numerical error vs FP64 reference, zero NaN/Inf outputs, and physical hardware bandwidth/GFLOPS roofline feasibility.
---

# OpenGPUKernelPerfBench Roofline Feasibility & FP64 Accuracy Harness (`open-gpu-kernel-perf-bench`)

CUDA, Triton, Tinygrad, and WGSL compute-kernel benchmarking harness verifying numerical error vs FP64 reference, zero NaN/Inf outputs, and physical hardware bandwidth/GFLOPS roofline feasibility.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-gpu-kernel-perf-bench --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`ir_stats_and_differential_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-gpu-kernel-perf-bench --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Verify numerical outputs contain zero NaN/Inf and stay within declared FP64 reference tolerance.
- Reject physically impossible benchmark claims exceeding hardware peak bandwidth or peak GFLOPS.
