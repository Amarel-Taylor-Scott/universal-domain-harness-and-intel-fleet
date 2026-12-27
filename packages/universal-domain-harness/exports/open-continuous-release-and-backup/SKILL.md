---
name: open-continuous-release-and-backup
description: Automates zero-PII public GitHub monorepo packaging, graph/items.jsonl Intel feed updates, GitHub Actions CI checks, crash-consistent hot SQLite .backup snapshots, SHA256SUMS receipts, and strictly additive rclone cloud backups.
---

# OpenContinuousReleaseAndBackup GitHub Feed, CI & Immutable Cloud Backup Harness (`open-continuous-release-and-backup`)

Automates zero-PII public GitHub monorepo packaging, graph/items.jsonl Intel feed updates, GitHub Actions CI checks, crash-consistent hot SQLite .backup snapshots, SHA256SUMS receipts, and strictly additive rclone cloud backups.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-continuous-release-and-backup --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`database_and_governance_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-continuous-release-and-backup --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Fail closed on any detected secret, email, or sender key before committing or uploading to public GitHub.
- Always use SQLite Connection.backup() for crash-consistent WAL backups and strictly additive rclone copy (never destructive sync/delete).
