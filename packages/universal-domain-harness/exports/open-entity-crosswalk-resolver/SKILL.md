---
name: open-entity-crosswalk-resolver
description: Public-record entity crosswalk harness resolving organizations across SEC CIK, SAM UEI, DUNS, OSHA/DOL/EPA IDs, and state corporate filings with explicit provenance and zero speculative false merges.
---

# OpenEntityCrosswalkResolver Official Registry ID Resolution Harness (`open-entity-crosswalk-resolver`)

Public-record entity crosswalk harness resolving organizations across SEC CIK, SAM UEI, DUNS, OSHA/DOL/EPA IDs, and state corporate filings with explicit provenance and zero speculative false merges.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-entity-crosswalk-resolver --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`investigation_persistence_probe`, `evidence_integrity_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-entity-crosswalk-resolver --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Require matching official registry IDs, filings, or exact registered addresses before linking two entity names.
- Keep all entity overlaps framed strictly as verifiable leads, never unverified accusations.
