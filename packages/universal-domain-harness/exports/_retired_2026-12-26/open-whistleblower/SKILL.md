---
name: open-whistleblower
description: Privacy-first local-only whistleblower evidence organizer and statutory jurisdiction/deadline router (SWC, SEC TCR, OSHA, DOL, DOJ FCA, CFTC, IRS).
---

# OpenWhistleblower Harness (`open-whistleblower`)

Privacy-first local-only whistleblower evidence organizer and statutory jurisdiction/deadline router (SWC, SEC TCR, OSHA, DOL, DOJ FCA, CFTC, IRS).

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-whistleblower --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`evidence_integrity_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-whistleblower --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Operate strictly in local private mode (allow_public_intel: false); never upload witness identities, emails, phone numbers, or case files to public APIs.
- Enforce calibrated OPSEC non-over-halt checks so unrelated safe operations are never disrupted.
- Document exact statutory filing deadlines, agency routing rules, and attorney-privilege reminders with primary citations.
