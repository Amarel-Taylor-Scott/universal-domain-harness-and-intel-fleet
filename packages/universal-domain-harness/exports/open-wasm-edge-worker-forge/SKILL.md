---
name: open-wasm-edge-worker-forge
description: Edge Worker and WebAssembly (WASM, workerd, Wasmtime, Spin) engineering harness enforcing bundle size caps, cold-start latency budgets, compatibility dates, and zero host-only Node builtin imports.
---

# OpenWasmEdgeWorkerForge Bundle Size, Cold-Start & Edge Runtime Harness (`open-wasm-edge-worker-forge`)

Edge Worker and WebAssembly (WASM, workerd, Wasmtime, Spin) engineering harness enforcing bundle size caps, cold-start latency budgets, compatibility dates, and zero host-only Node builtin imports.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-wasm-edge-worker-forge --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`supply_chain_and_ci_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-wasm-edge-worker-forge --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Block host-only Node builtins (fs, child_process, cluster, net) before edge deployment.
- Keep bundle bytes and cold-start latency strictly within declared edge NodeGrid ceilings.
