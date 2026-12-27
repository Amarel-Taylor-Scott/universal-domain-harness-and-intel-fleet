---
name: open-pacer
description: Continual learning, scenario pacing, and multi-axis evaluation harness enforcing headroom pre-gates, distinct-weight SHA-256 minting, and zero-forgetting checks.
---

# OpenPACER AdaptiveML Harness (`open-pacer`)

Continual learning, scenario pacing, and multi-axis evaluation harness enforcing headroom pre-gates, distinct-weight SHA-256 minting, and zero-forgetting checks.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-pacer --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`numeric_kernel_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-pacer --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Run a zero-shot parent headroom pre-gate before spending training compute; skip axes already solved above floor.
- Mint a new model version only when alpha > 0 and weights_sha256 differs from the parent checkpoint.
- Never spend cloud model credits or paid inference without checking provider cost ledgers first.
