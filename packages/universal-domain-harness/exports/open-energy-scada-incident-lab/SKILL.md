---
name: open-energy-scada-incident-lab
description: Aligns PHMSA/EIA incident telemetry, SCADA valve state logs, and operator radio transcripts to verify lockout-tagout chronology and causal failure cascades.
---

# OpenEnergyScadaIncidentLab Grid, Pipeline & Refinery Causal Forensics Harness (`open-energy-scada-incident-lab`)

Aligns PHMSA/EIA incident telemetry, SCADA valve state logs, and operator radio transcripts to verify lockout-tagout chronology and causal failure cascades.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-energy-scada-incident-lab --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`verbatim_transcript_and_causal_probe`, `spatiotemporal_5w1h_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-energy-scada-incident-lab --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Cross-check operator verbal lockout statements against physical sensor state telemetry with exact UTC timestamps.
- Never skip upstream causal prerequisites or allow post-event timestamps to point backward.
