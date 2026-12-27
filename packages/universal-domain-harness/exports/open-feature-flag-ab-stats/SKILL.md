---
name: open-feature-flag-ab-stats
description: Online A/B testing and feature-flag experimentation harness (GrowthBook, PostHog) running Pearson chi-square Sample Ratio Mismatch (SRM) tests, arm sample-size floors, and exact relative lift verification.
---

# OpenFeatureFlagABStats SRM Chi-Square & Experimentation Math Harness (`open-feature-flag-ab-stats`)

Online A/B testing and feature-flag experimentation harness (GrowthBook, PostHog) running Pearson chi-square Sample Ratio Mismatch (SRM) tests, arm sample-size floors, and exact relative lift verification.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-feature-flag-ab-stats --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`ir_stats_and_differential_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-feature-flag-ab-stats --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Always check Sample Ratio Mismatch via chi-square before trusting any A/B lift result; fail closed on SRM violations.
- Verify minimum sample sizes per arm and exact relative lift equations mechanically.
