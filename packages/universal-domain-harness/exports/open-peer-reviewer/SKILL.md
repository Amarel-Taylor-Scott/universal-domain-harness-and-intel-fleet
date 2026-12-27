---
name: open-peer-reviewer
description: Adversarial independent review harness auditing git diffs, AST magic-number debt, domain-agnostic naming, PII/secret hygiene, benchmark contamination, database health, and visual renders before any promotion.
---

# OpenPeerReviewer Independent Maker != Checker Harness (`open-peer-reviewer`)

Adversarial independent review harness auditing git diffs, AST magic-number debt, domain-agnostic naming, PII/secret hygiene, benchmark contamination, database health, and visual renders before any promotion.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-peer-reviewer --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`database_and_governance_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-peer-reviewer --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Never rubber-stamp builder output; verify every claim against live code, test output, or captured screenshots.
- Return an explicit ship, needs_revision, or blocked verdict backed by file-level evidence and 0-100 confidence.
