---
name: open-transcript-forensics-bench
description: Real-case benchmark and transcript-analysis harness built over lawful public criminal archives (FBI Vault, CourtListener RECAP, National Registry of Exonerations, Oyez, Yale Avalon historic trials, NTSB dockets, SEC Litigation, GovInfo hearings) compiling contamination-free 12-industry 5W1H evaluation suites with matched benign twins.
---

# OpenTranscriptForensicsBench Public Criminal, Court & Multi-Industry Case Corpus Harness (`open-transcript-forensics-bench`)

Real-case benchmark and transcript-analysis harness built over lawful public criminal archives (FBI Vault, CourtListener RECAP, National Registry of Exonerations, Oyez, Yale Avalon historic trials, NTSB dockets, SEC Litigation, GovInfo hearings) compiling contamination-free 12-industry 5W1H evaluation suites with matched benign twins.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-transcript-forensics-bench --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`spatiotemporal_5w1h_probe`, `benchmark_suite_audit_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-transcript-forensics-bench --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Use exclusively lawful public-domain or open-government records and keep personal/private case data strictly offline.
- Pair every adversarial investigative trap (alibi conflict, premature closure, accounting imbalance) with a matched benign control twin.
