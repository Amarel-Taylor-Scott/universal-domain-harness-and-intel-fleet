---
name: open-abstain-calibrator
description: Epistemic calibration harness auditing 0-100 four-axis confidence scores (search_relevance, source_confidence, claim_support, permission_to_act) against actual evidence completeness, blocking overconfident conclusions and enforcing honest abstention.
---

# OpenAbstainCalibrator 4-Axis Confidence & Honest-Abstention Harness (`open-abstain-calibrator`)

Epistemic calibration harness auditing 0-100 four-axis confidence scores (search_relevance, source_confidence, claim_support, permission_to_act) against actual evidence completeness, blocking overconfident conclusions and enforcing honest abstention.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-abstain-calibrator --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`investigation_persistence_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-abstain-calibrator --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Never collapse retrieval relevance, source reliability, claim support, and permission to act into one opaque number.
- Force explicit abstention whenever open unknowns or unreconciled contradictions exceed tolerance.
