---
name: open-rag-graph-db-architect
description: Provisions, tunes, and benchmarks multi-database knowledge stacks (SQLite WAL + FTS5 + Cosine Vector + Typed Knowledge Graph, Governance SQLite, DuckDB + Parquet warehouse, and PostgreSQL + pgvector HNSW + RLS DDL) with tenant isolation, supersession, and conflict surfacing verification.
---

# OpenRagGraphDBArchitect Multi-Database Provisioner Harness (`open-rag-graph-db-architect`)

Provisions, tunes, and benchmarks multi-database knowledge stacks (SQLite WAL + FTS5 + Cosine Vector + Typed Knowledge Graph, Governance SQLite, DuckDB + Parquet warehouse, and PostgreSQL + pgvector HNSW + RLS DDL) with tenant isolation, supersession, and conflict surfacing verification.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-rag-graph-db-architect --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`database_and_governance_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-rag-graph-db-architect --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Verify SQLite WAL mode, PRAGMA integrity_check, tenant scope_id firewall isolation, newer_than supersession, and disagrees_with conflict surfacing live before approving a stack.
- Always emit portable SQL/DDL migrations alongside local zero-burn SQLite + DuckDB/Parquet stores.
