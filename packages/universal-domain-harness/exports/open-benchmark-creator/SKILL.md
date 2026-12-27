---
name: open-benchmark-creator
description: End-to-end deterministic benchmark authoring harness building sealed, contamination-free evaluation suites with SHA-256 input hashes, public_dev vs sealed_heldout splits, paired benign twins, deterministic oracles, raw denominator scorers, and explicit recorded vs synthetic_fixture provenance.
---

# OpenBenchmarkCreator Harness (`open-benchmark-creator`)

End-to-end deterministic benchmark authoring harness building sealed, contamination-free evaluation suites with SHA-256 input hashes, public_dev vs sealed_heldout splits, paired benign twins, deterministic oracles, raw denominator scorers, and explicit recorded vs synthetic_fixture provenance.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-benchmark-creator --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`benchmark_suite_audit_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-benchmark-creator --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Never leak expected answers, hidden test cases, or verifier code into visible prompts or public_dev fixtures.
- Enforce zero SHA-256 or normalized-text collisions between public_dev and sealed_heldout splits before publishing.
- Pair adversarial or hard positive tasks with benign twins / negative controls so models cannot game the benchmark via constant refusal or constant flagging.
- Tag every item explicitly as recorded (citing primary external source) or synthetic_fixture (never presenting synthetic fixtures as real-world evidence).
