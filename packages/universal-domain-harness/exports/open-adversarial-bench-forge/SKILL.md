---
name: open-adversarial-bench-forge
description: Adversarial, safety, edge-case, and anti-gaming benchmark builder crafting matched adversarial + benign-twin pairs, premature-closure traps, prompt-injection tests, and multi-stage pre-split collision certification.
---

# OpenAdversarialBenchForge Harness (`open-adversarial-bench-forge`)

Adversarial, safety, edge-case, and anti-gaming benchmark builder crafting matched adversarial + benign-twin pairs, premature-closure traps, prompt-injection tests, and multi-stage pre-split collision certification.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-adversarial-bench-forge --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`benchmark_suite_audit_probe`, `evidence_integrity_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-adversarial-bench-forge --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Every adversarial trap must have a matched benign twin testing over-refusal or false-alarm failure modes.
- Score sensitivity and specificity separately with raw numerator/denominator counts; never hide failure buckets inside one blended average.
