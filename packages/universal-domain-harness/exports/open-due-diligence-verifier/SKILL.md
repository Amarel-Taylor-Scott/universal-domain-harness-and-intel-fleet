---
name: open-due-diligence-verifier
description: Commercial and technical due-diligence harness triangulating pricing schedules, security advisories (CISA KEV/OSV), repository maintenance velocity, SPDX licenses, and contract clauses into one audited dossier.
---

# OpenDueDiligenceVerifier Multi-Source Vendor, OSS & Counterparty Harness (`open-due-diligence-verifier`)

Commercial and technical due-diligence harness triangulating pricing schedules, security advisories (CISA KEV/OSV), repository maintenance velocity, SPDX licenses, and contract clauses into one audited dossier.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-due-diligence-verifier --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`investigation_persistence_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-due-diligence-verifier --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Triangulate marketing claims against independent primary registries (security advisories, commit velocity, public pricing, terms).
- Score source confidence and claim support separately and flag missing disclosures explicitly.
