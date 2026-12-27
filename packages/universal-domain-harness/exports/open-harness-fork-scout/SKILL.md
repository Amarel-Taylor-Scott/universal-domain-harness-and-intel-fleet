---
name: open-harness-fork-scout
description: Discovers, compares, and audits open-source agent harnesses, actively diverged GitHub forks, MCP server toolkits, and prompt-pack ecosystems, indexing parent-to-fork built_on and alternative_to edges into local Hybrid RAG + Graph.
---

# OpenHarnessForkScout Harness (`open-harness-fork-scout`)

Discovers, compares, and audits open-source agent harnesses, actively diverged GitHub forks, MCP server toolkits, and prompt-pack ecosystems, indexing parent-to-fork built_on and alternative_to edges into local Hybrid RAG + Graph.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-harness-fork-scout --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`harness_fork_audit_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-harness-fork-scout --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Filter candidate harnesses and forks strictly by verified SPDX license, recent push activity, and real divergence beyond upstream.
- Record parent-to-fork built_on edges and peer alternative_to edges inside the local Hybrid RAG + Graph store.
- Reject lure repositories, unmaintained clones, and non-permissive code before recommending adoption.
