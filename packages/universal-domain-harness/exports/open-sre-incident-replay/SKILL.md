---
name: open-sre-incident-replay
description: Site reliability and incident postmortem harness verifying exact SLO error-budget minutes, multi-window burn-rate arithmetic, chronological timeline ordering, and tracked remediation actions.
---

# OpenSREIncidentReplay SLO Burn-Rate & Deterministic Postmortem Harness (`open-sre-incident-replay`)

Site reliability and incident postmortem harness verifying exact SLO error-budget minutes, multi-window burn-rate arithmetic, chronological timeline ordering, and tracked remediation actions.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-sre-incident-replay --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`formal_and_dimensional_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-sre-incident-replay --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Compute error-budget minutes (window * (1 - SLO)) and burn rate (observed_bad / (1 - SLO)) mechanically to prevent misconfigured alerts.
- Require monotonically ordered UTC timeline events and concrete remediation owners/actions.
