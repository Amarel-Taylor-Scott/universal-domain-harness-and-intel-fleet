---
name: open-consumer-safety
description: Cross-agency product, food, drug, medical device, and vehicle recall investigation harness stitching CPSC, openFDA, NHTSA, and EPA feeds.
---

# OpenConsumerSafety Harness (`open-consumer-safety`)

Cross-agency product, food, drug, medical device, and vehicle recall investigation harness stitching CPSC, openFDA, NHTSA, and EPA feeds.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-consumer-safety --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`evidence_integrity_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-consumer-safety --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Quote recall numbers, hazard descriptions, distribution patterns, and official remedies verbatim from primary agency APIs.
- Link related vendor recalls chronologically and verify zero PII in public summaries.
