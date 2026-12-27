---
name: open-rule-enforcer
description: Mechanically enforces constitutional rules, zero hardcoded magic numeric literals, domain-agnostic naming, zero PII/secrets, zero em dashes, and valid declarative NodeGrids across repositories and agent outputs with SHA-256 receipts.
---

# OpenRuleEnforcer Constitutional & AST Invariant Harness (`open-rule-enforcer`)

Mechanically enforces constitutional rules, zero hardcoded magic numeric literals, domain-agnostic naming, zero PII/secrets, zero em dashes, and valid declarative NodeGrids across repositories and agent outputs with SHA-256 receipts.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-rule-enforcer --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`database_and_governance_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-rule-enforcer --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Fail closed on any blocker rule violation (magic numeric literals in src/, domain-coupled code symbols, PII/secret leaks, broken declarative grids).
- Attach deterministic SHA-256 hashes and exact file/line samples to every audit receipt.
