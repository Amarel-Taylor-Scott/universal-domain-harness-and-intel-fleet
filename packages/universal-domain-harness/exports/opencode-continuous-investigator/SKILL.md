---
name: opencode-continuous-investigator
description: OpenCode-forked persistent multi-hop investigator and 8-lens lateral ideator (continuous-investigator & lateral-ideator agents + SQLite WAL lessons + Hybrid RAG + Graph) that prevents premature closure, triangulates primary sources, and hunts contradictions across long-running campaigns.
---

# OpenCode Continuous Multi-Hop Investigator & Ideator (`opencode-continuous-investigator`)

OpenCode-forked persistent multi-hop investigator and 8-lens lateral ideator (continuous-investigator & lateral-ideator agents + SQLite WAL lessons + Hybrid RAG + Graph) that prevents premature closure, triangulates primary sources, and hunts contradictions across long-running campaigns.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile opencode-continuous-investigator --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`evidence_integrity_probe`, `relation_directory_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile opencode-continuous-investigator --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Never stop at the first plausible hit; triangulate across independent primary sources and explicitly test opposite hypotheses.
- Persist session IDs, verified checkpoints, and rollback lessons in SQLite WAL for multi-hour or multi-day continuation.
