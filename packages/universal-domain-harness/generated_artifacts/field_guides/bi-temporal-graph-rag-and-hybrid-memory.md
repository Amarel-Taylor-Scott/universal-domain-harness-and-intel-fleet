# Bi-Temporal GraphRAG and Multi-Database Agent Memory

*Combining lexical FTS5, deterministic vectors, typed supersession edges, and analytical Parquet stores*

- **Generated (UTC):** `2026-12-27T05:23:13Z`
- **Provenance:** `recorded`
- **Source Telemetry SHA-256:** `e45d21ce1bed2cd4739aa4d3311224941bae2f9ccf92fa6055cef39553400007`

## Core Operating Principles

1. Fuse lexical BM25 (FTS5), hashed token/ngram cosine similarity, and multi-hop typed graph traversal inside one ACID SQLite WAL store for $0 local operation.
2. Resolve stale facts through explicit newer_than supersession edges and surface contradictions via disagrees_with edges rather than silently deleting prior records.
3. Enforce strict tenant scope_id partitioning across every table and mirror isolation in PostgreSQL Row-Level Security (RLS) migrations.
4. Export analytical telemetry to DuckDB and Parquet so offline aggregations never contend with live operational writers.

## Recorded Local Evidence

- Spider fleet tracked sources: `489` with `273` live verified submissions and `66` enrichments.
- Hybrid RAG + Graph store: `410` nodes and `709` typed edges across `6` isolated scopes.
- Continuous improver runs: `4` kept passes and `1` automatic git rollbacks.
- Durable discovery queue: `100` queued candidates ready for graduation.

## Distilled Meta-Learning Rules Applied

- `ml_refusal_page_missing_words`: Ground every claim sentence in literal phrases printed on the fetched public backing page, and map GitHub blob URLs to raw.githubusercontent.com before local word-overlap evaluation.
- `ml_refusal_short_length_bounds`: Clamp the short summary field strictly below 110 characters via sanitize_plain_prose and guarantee a non-empty plain-text title and body before precheck.
- `ml_refusal_future_date_clamp`: Clamp every document publication date (at) strictly to UTC today or earlier so advance-filed regulatory notices never fail temporal prechecks.
- `ml_refusal_connections_shape`: Validate optional connections arrays against the live API schema contract or omit unverified connection objects before dispatching POST /bits.
- `ml_refusal_hidden_invisible_unicode`: Strip all Unicode category Cf invisible format characters (zero-width spaces, soft hyphens, BOM) from title, short, text, and code examples before precheck.
- `ml_refusal_address_in_attribute`: Keep URLs and www host addresses strictly inside the top-level link field (or explicitly typed raw_file fields), never inside prose or free-text attributes.
- `ml_fleet_checked_acceptance_rate`: Prioritize primary-source documentation, raw SPDX repositories, and literal numeric pricing pages that consistently score above the lane floor.
- `ml_monotonic_git_rollback_protection`: Always pair headless visual/code probes with automatic git rollback so runtime regressions revert cleanly while keeping verified structural gains.
- `ml_rollback_guard_pass-motion-feel-and-audio`: Run console/page error checks immediately after shader or runtime motion edits and reject any pass with non-zero runtime errors.
- `ml_winning_track_pass-gameplay-ideas-and-storytelling`: Sequence silhouette geometry, procedural PBR materials, calibrated lighting, and gameplay telemetry passes in isolated git checkpoints.
- `ml_rag_graph_density_and_feedback`: Log retrieval_feedback outcomes after every agent lookup and connect new syntheses via derived_from and newer_than edges to enable bi-temporal lineage.
- `ml_durable_queue_graduation_backlog`: Drain highest-priority queued discoveries into declarative target packs, Relation Atlas entries, or verified skill blueprints on each Stream 16 cycle.

## Primary Reference Implementations

- **Graphiti Bi-Temporal Knowledge Graph Memory**: https://github.com/getzep/graphiti
- **LightRAG Dual-Level Graph Retrieval**: https://github.com/HKUDS/LightRAG
- **HippoRAG 2 Hippocampal Associative Indexing**: https://github.com/OSU-NLP-Group/HippoRAG
- **Letta OS-Style Tiered Agent Memory**: https://github.com/letta-ai/letta

## Live High-Scoring Verified Intel Exemplars

- **Cloudflare Workers compute pricing and included quotas** (checker score `97`, bit `b_4848291117e6b34149b5`): https://developers.cloudflare.com/workers/platform/pricing/
- **Jobber field service CRM and dispatch pricing** (checker score `96`, bit `b_11105f95b0072086e854`): https://www.getjobber.com/pricing/
- **Resend transactional email API pricing and monthly limits** (checker score `95`, bit `b_2a1d4e4ff717b2c7e23f`): https://resend.com/pricing
- **Shopify ecommerce store plan and transaction pricing** (checker score `95`, bit `b_0824d9e0c1aba95b9efc`): https://www.shopify.com/pricing
