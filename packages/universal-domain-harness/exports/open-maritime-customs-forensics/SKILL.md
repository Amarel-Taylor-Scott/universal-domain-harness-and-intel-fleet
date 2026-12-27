---
name: open-maritime-customs-forensics
description: Cross-checks vessel AIS transponder trajectories, Haversine steaming speeds, port crane timestamps, and customs manifests to detect GNSS spoofing, dark-ship transfers, and tariff ledger discrepancies.
---

# OpenMaritimeCustomsForensics AIS Vessel Tracking & Bill-of-Lading Audit Harness (`open-maritime-customs-forensics`)

Cross-checks vessel AIS transponder trajectories, Haversine steaming speeds, port crane timestamps, and customs manifests to detect GNSS spoofing, dark-ship transfers, and tariff ledger discrepancies.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-maritime-customs-forensics --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`spatiotemporal_5w1h_probe`, `infra_ledger_and_urdf_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-maritime-customs-forensics --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Detect physically impossible vessel displacements between consecutive AIS timestamps via Haversine speed bounds.
- Frame all AIS gaps or manifest discrepancies strictly as investigative leads requiring port-authority corroboration.
