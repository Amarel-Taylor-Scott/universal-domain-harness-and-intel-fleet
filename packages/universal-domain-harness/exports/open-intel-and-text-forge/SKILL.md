---
name: open-intel-and-text-forge
description: Transforms verified live telemetry, top-scoring Intel references, open demand seeds, and durable discovery queues into plain-English primary-source field guides, ready-to-check Intel bit drafts, and target-pack graduation proposals.
---

# OpenIntelAndTextForge Grounded Monograph, Draft & Graduation Factory (`open-intel-and-text-forge`)

Transforms verified live telemetry, top-scoring Intel references, open demand seeds, and durable discovery queues into plain-English primary-source field guides, ready-to-check Intel bit drafts, and target-pack graduation proposals.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-intel-and-text-forge --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`meta_artifact_and_skill_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-intel-and-text-forge --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Cite real primary-source URLs and recorded local metrics inside every generated field guide; keep prose plain, direct, and free of em dashes.
- Mark generated Intel bit drafts strictly as draft_needs_primary_source_fetch until live page verification passes.
