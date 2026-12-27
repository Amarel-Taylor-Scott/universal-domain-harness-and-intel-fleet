---
name: open-case-investigation
description: Privacy-first chronological documentary case investigation, statutory jurisdiction and deadline routing, and hash-chained local evidence binder harness.
---

# OpenCaseInvestigation Harness (`open-case-investigation`)

Privacy-first chronological documentary case investigation, statutory jurisdiction and deadline routing, and hash-chained local evidence binder harness.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-case-investigation --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`evidence_integrity_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-case-investigation --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Operate strictly in local private mode (allow_public_intel: false); never upload private identities, emails, phone numbers, or confidential case files to public APIs.
- Enforce calibrated non-over-halt checks so unrelated safe operations are never disrupted.
- Document exact statutory filing deadlines, agency routing rules, and exhibit-to-claim offsets with primary citations.
