# Architecture and Operations Manual

## 1. System Overview

This platform connects three cooperating packages into a closed-loop, self-improving intelligence and software-engineering system grounded in `https://intel.teleionlabs.com`:

1. **`universal-domain-harness` (Execution, Memory, Verification & Synthesis Kernel):**
   - **70 declarative harness profiles** across 3D graphics, game engineering, simulations, media remixing, stream clipping, video-to-3D/Three.js/3DGS reconstruction, skeletal rigging/mocap, procedural audio-as-code synthesis, formal verification, watertight CAD/PCB hardware DFM, WCAG 2.2 accessibility, quarantine-gated browser agents, zero-loss SQLite/SQL schema migrations, chaos DR restore drills, trade pricebooks, SaaS cost-trap diffs, startup grants/insurance eligibility, multilingual localization, API contract diffs, SRE SLO replay, unit economics, continuous release/backup operations, due diligence, FOIA/public records, statistical anomaly auditing, multi-DB RAG+Graph architecture, constitutional rule enforcement, hierarchy orchestration, benchmark authoring, meta-learning, skill synthesis, and jagged-frontier pushing.
   - **67,200 compiled prompt/code variations** (`70` profiles x `12` languages x `10` visual/technical styles x `8` prompt-pack modes).
   - **22 deterministic headless verification probes:** `web_visual_probe`, `state_graph_probe`, `mesh_asset_probe`, `media_stream_probe`, `numeric_kernel_probe`, `policy_and_code_probe`, `evidence_integrity_probe`, `public_records_request_probe`, `statistical_anomaly_probe`, `harness_fork_audit_probe`, `relation_directory_probe`, `creator_publish_preflight_probe`, `benchmark_suite_audit_probe`, `database_and_governance_probe`, `meta_artifact_and_skill_probe`, `media_to_spatial_probe`, `commercial_arithmetic_probe`, `skeletal_and_dfm_asset_probe`, `accessibility_and_action_probe`, `migration_and_restore_probe`, `formal_and_dimensional_probe`, and `eligibility_and_localization_probe`.
   - **29-tool stdio MCP server** exposing preflight, verification, variation compilation, Hybrid RAG+Graph ingestion/querying, fork scouting, 8-lens relation exploration, 4-tier DB provisioning, hierarchy DAG auditing, mechanical rule enforcement, meta-learning extraction, skill synthesis, field-guide forging, jagged-frontier pushing, stream clipping, video-to-3D reconstruction, commercial arithmetic audits, skeletal/DFM asset audits, WCAG/browser quarantine checks, live sandbox migration/restore drills, formal/SI/API/SLO audits, and eligibility/localization parity checks.

2. **`universal-intel-spiders` (Persistent Polite Harvesting & Self-Auditing Fleet):**
   - **18 autonomous streams** (`stream_01` through `stream_18`) orchestrated by `19` `systemd --user` timers (`flock`-guarded, `Nice=12`, `MemoryMax=512M`) plus an hourly dashboard refresher, automated GitHub/Drive feed sync, and daily live sandbox chaos restore drills.
   - **42 multi-industry target packs** and **240 cataloged public search engines, package registries, and research hubs**.
   - **Closed-loop quality gates:** Every candidate bit passes invisible-Unicode `Cf` stripping, em-dash removal, literal backing-page overlap verification (`LocalBitEvaluator`), and Intel's live 7-dimension `/bits/check` rubric (`beyond_search: 24`, `concrete_and_verifiable: 16`, `ready_to_act_on: 15`, `primary_source_backing: 13`, `business_market_fit: 12`, `fresh_and_current: 10`, `findable_and_structured: 10` with the `+15` substance-first cap).

3. **`opencode-continuous-improver` (Persistent Git-Checkpointed Agent Loop):**
   - **15 native primary OpenCode agents** configured both via workspace `.opencode/` overlay and a verified unified patch (`opencode_fork/upstream_agent_ts.patch`).
   - **Monotonic Keep / Automatic Rollback:** Every pass runs inside an isolated git checkpoint; any runtime error or composite quality drop triggers immediate `git reset --hard`, logs the failure lesson into `improvement_ledger.sqlite`, and adapts track selection via `select_next_track_adaptive`.

## 2. Multi-Database Stack & Governance Hierarchy

- **Tier 1 (Operational RAG + Typed Graph):** Pure SQLite WAL combining FTS5 BM25, deterministic hashed token/character-ngram cosine vectors, multi-hop typed graph traversal (`newer_than`, `disagrees_with`, `belongs_to`, `alternative_to`, `replaces_cheaper`, `compiles_to`, `scaffolds`, `derived_from`), and strict `scope_id` tenant isolation.
- **Tier 2 (Governance & Provenance SQLite):** Immutable run receipts, rule audits, and queue state (`durable_queue.sqlite` with lease timeouts and DLQ tracking).
- **Tier 3 (Analytical Warehouse):** DuckDB + Parquet exports for offline metric aggregation without contending with live SQLite WAL writers.
- **Tier 4 (Cloud/Enterprise Migration DDL):** Generated PostgreSQL + `pgvector` HNSW + Row-Level Security (`RLS`) SQL schemas.
- **7-Role Governance Hierarchy DAG:** Constitution (Tier 0) -> Executive Coordinator (Tier 1) -> Independent Reviewer & DB Architect (Tier 2) -> Builders & Spider Fleet (Tier 3) -> Sandboxed Leaf Probes (Tier 4), mechanically verified for acyclicity, permission monotonicity, escalation targets, and Maker != Checker separation.

## 3. Meta-Learning, Jagged Frontier & Media-to-Spatial Pipelines

- **Meta-Learning & Skill Factory (`Stream 16`):** Periodically mines all local SQLite stores (`spider_fleet.sqlite`, `durable_queue.sqlite`, `hybrid_rag_graph.sqlite`, `improvement_ledger.sqlite`), extracts empirical `recorded` rules, writes bi-temporal `newer_than` digests into `meta_learning_memory`, increments `SKILL.md` versions via an **Append-Only Evolution Log** (preventing context collapse), and forges primary-source field guides and graduation proposals.
- **Jagged-Frontier Pusher (`open-jagged-frontier-pusher`):** Pulls live `/items.json`, `/wanted.json`, and `/todo.json` from `intel.teleionlabs.com`, scores all 8 frontier axes, flags remaining frontier valleys, and emits a contamination-free 16-task `universal.benchmark_suite_manifest.v1` verified by `benchmark_suite_audit_probe`.
- **Stream Clipping & Video-to-3D/Three.js (`open-stream-clipper`, `open-video-to-3d`, `open-video-to-threejs`, `open-spatial-splat-studio`):** Uses FFmpeg + NumPy + PIL to score motion/edge/contrast highlight peaks, render 9:16 loudnorm vertical MP4 clips under draft-only rights gates, extract keyframes/palettes/lighting vectors/camera drift/depth relief, export standalone valid glTF 2.0 PBR meshes (`mesh_asset_probe`), compile zero-CDN interactive WebGL2 recreations verified in headless Chromium (`web_visual_probe`), and emit drop-in Three.js `r188` ES modules plus Tier 2/3 VGGT/DUSt3R/COLMAP/Nerfstudio/3DGS upgrade recipes.

## 4. Backup & Disaster Recovery

Immutable timestamped snapshots are archived to Google Drive (`tamarel-fast:00_TELEION_MASTER_HUB/universal-harness-and-intel-backup-YYYY-MM-DD/`) with hot SQLite `.backup` copies, all generated skills/guides/benchmarks/proofs, and `SHA256SUMS.txt` integrity manifests.
