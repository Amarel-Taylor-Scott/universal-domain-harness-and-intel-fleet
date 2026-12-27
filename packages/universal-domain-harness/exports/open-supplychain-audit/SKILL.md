---
name: open-supplychain-audit
description: Corporate entity resolution, sanctions screening, and trade/environmental compliance audit harness over public customs, EPA, and corporate registries.
---

# OpenSupplyChainAudit Harness (`open-supplychain-audit`)

Corporate entity resolution, sanctions screening, and trade/environmental compliance audit harness over public customs, EPA, and corporate registries.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-supplychain-audit --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`evidence_integrity_probe`, `numeric_kernel_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-supplychain-audit --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Resolve corporate entities strictly from official registry IDs, addresses, and filings; record provenance on every graph edge.
- Surface conflicts with disagrees_with edges and retire stale registrations with newer_than edges without deleting history.
