---
name: open-public-docket-tracker
description: Public regulatory and open-records tracking harness monitoring Federal Register rules, comment-period deadlines, agency reading rooms, and statutory 20-business-day FOIA response clocks with watchlist re-opening.
---

# OpenPublicDocketTracker Regulatory Rulemaking & FOIA Clock Harness (`open-public-docket-tracker`)

Public regulatory and open-records tracking harness monitoring Federal Register rules, comment-period deadlines, agency reading rooms, and statutory 20-business-day FOIA response clocks with watchlist re-opening.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-public-docket-tracker --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`investigation_persistence_probe`, `public_records_request_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-public-docket-tracker --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Cite exact Federal Register document numbers, docket IDs, and statutory deadlines from primary agency endpoints.
- Keep FOIA transparency tracking cleanly separated from investigative anomaly scoring.
