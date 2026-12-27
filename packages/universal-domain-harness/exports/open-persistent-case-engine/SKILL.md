---
name: open-persistent-case-engine
description: Multi-day crash-safe investigator backed by InvestigationStateStore SQLite WAL (spawnable leads_frontier, ACH competing hypotheses + null hypothesis, SHA-256 exhibits, contradiction queue, dead-end registry, and stateless wakeup packets) gated by investigation_persistence_probe.
---

# OpenPersistentCaseEngine Multi-Hop SQLite Frontier & ACH Investigator (`open-persistent-case-engine`)

Multi-day crash-safe investigator backed by InvestigationStateStore SQLite WAL (spawnable leads_frontier, ACH competing hypotheses + null hypothesis, SHA-256 exhibits, contradiction queue, dead-end registry, and stateless wakeup packets) gated by investigation_persistence_probe.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-persistent-case-engine --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`investigation_persistence_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-persistent-case-engine --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Never close a case before reaching min_hop_depth, triangulating across >= 2 independent primary origins, testing H_null and rival hypotheses, draining high-priority leads, and reconciling contradictions.
- Compile fresh-context CASE_WAKEUP_PACKET.md across multi-day passes so hop 100 never suffers context decay.
