---
name: open-search-ranking-evaluator
description: Information-retrieval and RAG evaluation harness (Meilisearch, Typesense, FastEmbed, SQLite FTS5) computing exact NDCG@k, MRR@k, and Recall@k over graded relevance labels to prevent ranking drift.
---

# OpenSearchRankingEvaluator Hybrid Search NDCG@k, MRR & Recall Harness (`open-search-ranking-evaluator`)

Information-retrieval and RAG evaluation harness (Meilisearch, Typesense, FastEmbed, SQLite FTS5) computing exact NDCG@k, MRR@k, and Recall@k over graded relevance labels to prevent ranking drift.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-search-ranking-evaluator --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`ir_stats_and_differential_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-search-ranking-evaluator --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Measure NDCG@k, MRR@k, and Recall@k mechanically over fixed relevance judgments before and after any ranking weight change.
- Tag all metrics recorded or benchmark and keep evaluation queries separate from index tuning heuristics.
