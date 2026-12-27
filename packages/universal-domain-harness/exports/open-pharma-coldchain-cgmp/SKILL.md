---
name: open-pharma-coldchain-cgmp
description: Audits cGMP pharmaceutical manufacturing batch records, cold-chain 2C-8C storage telemetry, molar dilution calculations, and QA sign-off chronologies for bilocation or dimensional errors.
---

# OpenPharmaColdChainCGMP Batch Record, Temperature & QA Sign-Off Auditor (`open-pharma-coldchain-cgmp`)

Audits cGMP pharmaceutical manufacturing batch records, cold-chain 2C-8C storage telemetry, molar dilution calculations, and QA sign-off chronologies for bilocation or dimensional errors.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-pharma-coldchain-cgmp --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`spatiotemporal_5w1h_probe`, `formal_and_dimensional_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-pharma-coldchain-cgmp --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Verify every QA batch sign-off across plant locations obeys physical travel bounds and zero overlapping bilocation.
- Verify every dilution and assay step satisfies exact SI conservation within bounded tolerance.
