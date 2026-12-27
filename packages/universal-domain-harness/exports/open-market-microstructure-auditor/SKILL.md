---
name: open-market-microstructure-auditor
description: Audits public market manipulation enforcement patterns, trading-desk transcript contradictions, millisecond causal order-cancel chains, and 24-industry benchmark calibration scorecards.
---

# OpenMarketMicrostructureAuditor Order-Book Chronology, Transcript & Calibration Harness (`open-market-microstructure-auditor`)

Audits public market manipulation enforcement patterns, trading-desk transcript contradictions, millisecond causal order-cancel chains, and 24-industry benchmark calibration scorecards.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-market-microstructure-auditor --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`verbatim_transcript_and_causal_probe`, `benchmark_execution_scorecard_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-market-microstructure-auditor --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Recompute sensitivity, specificity, Brier score, and ECE directly from raw task results with zero unverified claims.
- Frame all anomalous order-cancel clusters strictly as investigative leads requiring exchange audit-trail corroboration.
