---
name: open-relation-atlas
description: Multi-perspective directory builder and lateral discovery harness that maps any topic across 8 explicit relational lenses (similar, systems, ideas, measurements, adjacent, tangential, opposite, complementary), persists typed graph edges, and generates browsable Markdown, JSON, and HTML directories.
---

# OpenRelationAtlas Directory & Lateral Explorer Harness (`open-relation-atlas`)

Multi-perspective directory builder and lateral discovery harness that maps any topic across 8 explicit relational lenses (similar, systems, ideas, measurements, adjacent, tangential, opposite, complementary), persists typed graph edges, and generates browsable Markdown, JSON, and HTML directories.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-relation-atlas --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`relation_directory_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-relation-atlas --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Never stop at nearest-neighbor similar results: always populate systems, ideas, measurements, adjacent, tangential cross-domain analogies, and explicit opposite inversions.
- Attach verifiable source URLs, analog 0-100 confidence scores, and recorded/benchmark/modeled provenance tags to every directory entry.
- Persist typed relational edges (similar_to, implemented_by, conceptualizes, measured_by, adjacent_to, tangential_to, opposite_of, complements) into the local Hybrid RAG + Graph store.
