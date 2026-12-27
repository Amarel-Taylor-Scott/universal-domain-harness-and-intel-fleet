---
name: open-ecosystem-integrator
description: Self-evolving new-system, new-project, and new-idea onboarding harness that discovers emerging tools/APIs, synthesizes grid-governed adapters, verifies conformance, and updates RAG+graph catalogs.
---

# OpenEcosystemIntegrator Harness (`open-ecosystem-integrator`)

Self-evolving new-system, new-project, and new-idea onboarding harness that discovers emerging tools/APIs, synthesizes grid-governed adapters, verifies conformance, and updates RAG+graph catalogs.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-ecosystem-integrator --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`policy_and_code_probe`, `numeric_kernel_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-ecosystem-integrator --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Verify SPDX license compatibility, primary API contract, and rate limits before proposing a new adapter.
- Generate strictly declarative JSON target packs and zero-hardcoded-value adapter stubs; never overwrite existing production files.
