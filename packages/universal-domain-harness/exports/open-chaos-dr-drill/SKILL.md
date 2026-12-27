---
name: open-chaos-dr-drill
description: Continuous disaster-recovery and chaos-testing harness that takes real backup artifacts, restores them inside disposable sandboxes, injects controlled faults (stale WAL sidecars, SHA-256 checks), and measures actual RTO/RPO without touching live production.
---

# OpenChaosDRDrill Sandbox Backup-Restore, Fault-Injection & RTO Harness (`open-chaos-dr-drill`)

Continuous disaster-recovery and chaos-testing harness that takes real backup artifacts, restores them inside disposable sandboxes, injects controlled faults (stale WAL sidecars, SHA-256 checks), and measures actual RTO/RPO without touching live production.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-chaos-dr-drill --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`migration_and_restore_probe`, `database_and_governance_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-chaos-dr-drill --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Treat any backup as unverified until a real sandbox restore passes SHA-256 parity, PRAGMA integrity_check, and RTO budget checks.
- Confine every chaos fault strictly to disposable sandbox copies; never inject faults into live production files.
