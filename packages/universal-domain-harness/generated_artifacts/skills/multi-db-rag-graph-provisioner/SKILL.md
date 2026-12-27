---
name: multi-db-rag-graph-provisioner
description: Provision, isolate, and benchmark a 4-tier database stack (SQLite WAL FTS5 + Vector + Typed Graph, Governance SQLite, DuckDB + Parquet warehouse, and Postgres + pgvector RLS DDL).
version: 1.9.0
provenance_tag: recorded
generated_at: 2026-12-27T07:31:06Z
grounded_learnings_count: 1
---

# multi-db-rag-graph-provisioner

Provision, isolate, and benchmark a 4-tier database stack (SQLite WAL FTS5 + Vector + Typed Graph, Governance SQLite, DuckDB + Parquet warehouse, and Postgres + pgvector RLS DDL).

Grounded against live local telemetry on 2026-12-27: 386 fleet submissions, 414 RAG graph nodes, 4 kept / 1 reverted improver passes, 150 queued graduation jobs.

## When To Use

Use whenever standing up a new agent memory store, upgrading retrieval fusion weights, enforcing tenant scope isolation, or verifying bi-temporal supersession and conflict surfacing.

## Execution Steps

1. Provision the 4-tier database stack via harness_cli.py setup-db-stack so SQLite WAL, Governance DB, DuckDB Parquet exports, and Postgres/pgvector RLS DDL are emitted deterministically.
2. Verify PRAGMA integrity_check == ok, WAL journal mode, and strict tenant scope_id firewall isolation across concurrent scopes.
3. Model evolving facts using explicit newer_than supersession edges and disagrees_with conflict edges instead of destructive overwrites.
4. Benchmark query latency across configured trials and confirm P95 latency stays below db_p95_latency_budget_ms.
5. Validate the emitted db_stack_health_receipt.json with database_and_governance_probe.

## Empirical Failure Anti-Patterns

- **ml_rag_graph_density_and_feedback** (recorded, confidence 85): Hybrid RAG + Graph holds 414 nodes and 761 typed edges across 6 isolated scopes (feedback events: 0). Mitigation: Log retrieval_feedback outcomes after every agent lookup and connect new syntheses via derived_from and newer_than edges to enable bi-temporal lineage.

## Verification Gate

Run these deterministic verification commands before marking work complete:

```bash
python3 packages/universal-domain-harness/src/harness_cli.py setup-db-stack --out /tmp/db_stack_check --scope check_tenant
python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-rag-graph-db-architect --target /tmp/db_stack_check/db_stack_health_receipt.json --out /tmp/db_verify
```

## Append-Only Evolution Log

- `2026-12-27` (v1): Synthesized/updated from `8aef71c9810d` with 1 empirical anti-patterns (recorded).
- `2026-12-27` (v2): Synthesized/updated from `399dd292b3bf` with 1 empirical anti-patterns (recorded).
- `2026-12-27` (v3): Synthesized/updated from `bea277afe56a` with 1 empirical anti-patterns (recorded).
- `2026-12-27` (v4): Synthesized/updated from `dcdc6fec6bc6` with 1 empirical anti-patterns (recorded).
- `2026-12-27` (v5): Synthesized/updated from `e45d21ce1bed` with 1 empirical anti-patterns (recorded).
- `2026-12-27` (v6): Synthesized/updated from `4b8c71f3ecef` with 1 empirical anti-patterns (recorded).
- `2026-12-27` (v7): Synthesized/updated from `a8941e98949b` with 1 empirical anti-patterns (recorded).
- `2026-12-27` (v8): Synthesized/updated from `24090e57fb2a` with 1 empirical anti-patterns (recorded).
- `2026-12-27` (v9): Synthesized/updated from `fa9b261d0b75` with 1 empirical anti-patterns (recorded).
