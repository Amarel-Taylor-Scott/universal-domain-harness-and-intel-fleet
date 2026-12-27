---
name: open-telecom-cdr-bgp-forensics
description: Audits cell-site sector handoffs, Haversine coverage feasibility, and RIPE RIS / RouteViews BGP routing announcements across 5W1H axes to surface impossible travel or prefix hijack sequences.
---

# OpenTelecomCdrBgpForensics Tower Handoff & Autonomous Routing Timeline Harness (`open-telecom-cdr-bgp-forensics`)

Audits cell-site sector handoffs, Haversine coverage feasibility, and RIPE RIS / RouteViews BGP routing announcements across 5W1H axes to surface impossible travel or prefix hijack sequences.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-telecom-cdr-bgp-forensics --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`spatiotemporal_5w1h_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-telecom-cdr-bgp-forensics --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Compute Haversine displacement between consecutive tower or PoP coordinates before flagging anomalous handoffs.
- Never include personal subscriber identifiers, phone numbers, or private IMEI/IMSI values in public artifacts.
