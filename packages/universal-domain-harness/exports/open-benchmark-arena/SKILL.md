---
name: open-benchmark-arena
description: Head-to-head A/B/N shootout harness comparing custom harnesses, forks, models, and NodeGrid generations with exact input hashes, latency/cost receipts, and zero contamination.
---

# OpenBenchmarkArena Harness (`open-benchmark-arena`)

Head-to-head A/B/N shootout harness comparing custom harnesses, forks, models, and NodeGrid generations with exact input hashes, latency/cost receipts, and zero contamination.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-benchmark-arena --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`numeric_kernel_probe`, `evidence_integrity_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-benchmark-arena --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Lock identical visible inputs, seeds, and scoring rubrics across every arm in a shootout and record input SHA-256 hashes.
- Report raw pass counts, denominators, error rates, latency, and cost separately; never cherry-pick or drop failed cases after the fact.
- Tag all metrics recorded or benchmark and keep synthetic fixtures strictly labeled as fixtures.
