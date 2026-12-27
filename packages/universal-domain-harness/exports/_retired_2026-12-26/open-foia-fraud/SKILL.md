---
name: open-foia-fraud
description: Surgical FOIA/public-records drafting and public-spending anomaly detection harness using USAspending, SAM.gov exclusions, Benford screens, and split-bid checks.
---

# OpenFOIAFraud Harness (`open-foia-fraud`)

Surgical FOIA/public-records drafting and public-spending anomaly detection harness using USAspending, SAM.gov exclusions, Benford screens, and split-bid checks.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-foia-fraud --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`evidence_integrity_probe`, `numeric_kernel_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-foia-fraud --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Scope FOIA requests tightly by agency, custodian, date range, and record type to meet 5 U.S.C. 552 and fee-waiver criteria.
- Run deterministic mathematical screens (Benford first-digit divergence, split-purchase bid-threshold clustering, shared vendor addresses, debarment matches).
- Explicitly label every anomaly an investigative lead, not proof of fraud or wrongdoing.
