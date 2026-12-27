---
name: open-sql-query-optimizer
description: Database query performance harness spinning up isolated SQLite sandboxes to run LIVE EXPLAIN QUERY PLAN checks, mechanically eliminating unindexed full-table scans and verifying query latency budgets.
---

# OpenSQLQueryOptimizer Live EXPLAIN QUERY PLAN & Index Coverage Harness (`open-sql-query-optimizer`)

Database query performance harness spinning up isolated SQLite sandboxes to run LIVE EXPLAIN QUERY PLAN checks, mechanically eliminating unindexed full-table scans and verifying query latency budgets.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-sql-query-optimizer --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`query_plan_and_crypto_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-sql-query-optimizer --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Never assume an index is used; verify every hot query live with EXPLAIN QUERY PLAN in an isolated sandbox.
- Fail closed on unindexed SCAN operations over production query paths.
