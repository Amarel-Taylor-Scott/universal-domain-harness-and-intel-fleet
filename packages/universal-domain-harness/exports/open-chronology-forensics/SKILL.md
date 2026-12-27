---
name: open-chronology-forensics
description: Forensic chronology harness ordering documentary exhibits by exact ISO timestamps and effective dates, detecting timeline gaps, preserving superseded versions via newer_than, and auditing citation offsets.
---

# OpenChronologyForensics Bi-Temporal Timeline & Gap Reconstruction Harness (`open-chronology-forensics`)

Forensic chronology harness ordering documentary exhibits by exact ISO timestamps and effective dates, detecting timeline gaps, preserving superseded versions via newer_than, and auditing citation offsets.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-chronology-forensics --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`investigation_persistence_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-chronology-forensics --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Distinguish event occurrence date, filing/publication date, and capture timestamp on every exhibit.
- Surface missing date windows explicitly as open unknowns rather than interpolating undocumented events.
