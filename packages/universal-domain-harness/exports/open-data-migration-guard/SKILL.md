---
name: open-data-migration-guard
description: Database migration and ETL reliability harness executing LIVE isolated SQLite sandbox roundtrips (seed -> forward migration -> integrity & row conservation -> idempotency re-run -> rollback verification) before touching production data.
---

# OpenDataMigrationGuard Zero-Loss Forward, Idempotent & Rollback ETL Harness (`open-data-migration-guard`)

Database migration and ETL reliability harness executing LIVE isolated SQLite sandbox roundtrips (seed -> forward migration -> integrity & row conservation -> idempotency re-run -> rollback verification) before touching production data.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-data-migration-guard --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`migration_and_restore_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-data-migration-guard --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Never run unverified schema DDL on production; always prove forward row conservation, idempotency, and clean rollback in an isolated sandbox first.
- Check PRAGMA integrity_check and foreign key constraints after both forward and rollback phases.
