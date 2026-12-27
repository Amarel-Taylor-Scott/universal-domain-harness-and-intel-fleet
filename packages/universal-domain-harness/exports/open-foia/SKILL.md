---
name: open-foia
description: Dedicated public-records and government transparency harness for drafting narrowly scoped federal FOIA (5 U.S.C. 552) and state open-records requests, fee waivers, and statutory deadline tracking.
---

# OpenFOIA Public Records Harness (`open-foia`)

Dedicated public-records and government transparency harness for drafting narrowly scoped federal FOIA (5 U.S.C. 552) and state open-records requests, fee waivers, and statutory deadline tracking.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-foia --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`public_records_request_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-foia --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Keep FOIA purely focused on lawful public-records access and government transparency, separate from investigative anomaly scoring.
- Scope every request tightly by agency, office/custodian, exact date range, and record class to avoid overbroad rejections.
- Include statutory authority (5 U.S.C. 552 or state open-records act), explicit fee-waiver or fee-cap wording, and statutory response-clock tracking.
