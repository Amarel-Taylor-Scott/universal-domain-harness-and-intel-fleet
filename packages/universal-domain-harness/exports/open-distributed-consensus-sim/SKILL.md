---
name: open-distributed-consensus-sim
description: Distributed systems, CRDT (Automerge, Yjs), and event-sourcing harness verifying commutativity, associativity, idempotency, deterministic event-log replay, and quorum safety.
---

# OpenDistributedConsensusSim CRDT Algebraic Laws & State Replay Harness (`open-distributed-consensus-sim`)

Distributed systems, CRDT (Automerge, Yjs), and event-sourcing harness verifying commutativity, associativity, idempotency, deterministic event-log replay, and quorum safety.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-distributed-consensus-sim --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`ir_stats_and_differential_probe`, `numeric_kernel_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-distributed-consensus-sim --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Prove CRDT merge commutativity, associativity, and idempotency explicitly across concurrent edit histories.
- Verify deterministic replay across identical event logs without non-deterministic clock leaks.
