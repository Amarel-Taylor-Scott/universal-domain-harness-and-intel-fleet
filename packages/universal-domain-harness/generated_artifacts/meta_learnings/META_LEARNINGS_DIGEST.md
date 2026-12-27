# Grounded Meta-Learnings Digest

- **Generated (UTC):** `2026-12-27T05:23:13Z`
- **Provenance:** `recorded`
- **Total Extracted Meta-Learnings:** `12`
- **Hybrid RAG Nodes / Edges Written (`meta_learning_memory`):** `13` / `13`
- **SHA-256 Receipt:** `e45d21ce1bed2cd4739aa4d3311224941bae2f9ccf92fa6055cef39553400007`

## Live Store Snapshots
- **Spider Fleet (`spider_fleet.sqlite`):** tracked sources=`489`, live submissions=`273`, enrichments=`66`, states=`{'refused': 1, 'shown': 79, 'waiting': 193}`
- **Durable Queue (`durable_queue.sqlite`):** status counts=`{'done': 36, 'queued': 100}`
- **Hybrid RAG + Graph (`hybrid_rag_graph.sqlite`):** nodes=`410`, edges=`709`, scopes=`6`
- **Continuous Improver Ledgers:** campaigns=`1`, kept passes=`4`, automatic rollbacks=`1`

## Extracted Empirical Rules & Meta-Learnings
### `ml_refusal_page_missing_words` (grounding_hygiene, confidence 94/100, `recorded`)
- **Observation:** Observed 9 refusal/precheck failures matching 'does not say enough'.
- **Actionable Rule:** Ground every claim sentence in literal phrases printed on the fetched public backing page, and map GitHub blob URLs to raw.githubusercontent.com before local word-overlap evaluation.
- **Evidence:** `packages/universal-intel-spiders/state/spider_fleet.sqlite, refusal_pattern:refusal_page_missing_words`

### `ml_refusal_short_length_bounds` (schema_bounds, confidence 95/100, `recorded`)
- **Observation:** Observed 10 refusal/precheck failures matching 'too long, too short'.
- **Actionable Rule:** Clamp the short summary field strictly below 110 characters via sanitize_plain_prose and guarantee a non-empty plain-text title and body before precheck.
- **Evidence:** `packages/universal-intel-spiders/state/spider_fleet.sqlite, refusal_pattern:refusal_short_length_bounds`

### `ml_refusal_future_date_clamp` (temporal_hygiene, confidence 94/100, `recorded`)
- **Observation:** Observed 9 refusal/precheck failures matching 'not lie ahead'.
- **Actionable Rule:** Clamp every document publication date (at) strictly to UTC today or earlier so advance-filed regulatory notices never fail temporal prechecks.
- **Evidence:** `packages/universal-intel-spiders/state/spider_fleet.sqlite, refusal_pattern:refusal_future_date_clamp`

### `ml_refusal_connections_shape` (payload_schema, confidence 100/100, `recorded`)
- **Observation:** Observed 15 refusal/precheck failures matching 'shape that work.txt describes'.
- **Actionable Rule:** Validate optional connections arrays against the live API schema contract or omit unverified connection objects before dispatching POST /bits.
- **Evidence:** `packages/universal-intel-spiders/state/spider_fleet.sqlite, refusal_pattern:refusal_connections_shape`

### `ml_refusal_hidden_invisible_unicode` (unicode_hygiene, confidence 92/100, `recorded`)
- **Observation:** Observed 7 refusal/precheck failures matching 'hidden signs'.
- **Actionable Rule:** Strip all Unicode category Cf invisible format characters (zero-width spaces, soft hyphens, BOM) from title, short, text, and code examples before precheck.
- **Evidence:** `packages/universal-intel-spiders/state/spider_fleet.sqlite, refusal_pattern:refusal_hidden_invisible_unicode`

### `ml_refusal_address_in_attribute` (attribute_hygiene, confidence 96/100, `recorded`)
- **Observation:** Observed 11 refusal/precheck failures matching 'only link belongs in link'.
- **Actionable Rule:** Keep URLs and www host addresses strictly inside the top-level link field (or explicitly typed raw_file fields), never inside prose or free-text attributes.
- **Evidence:** `packages/universal-intel-spiders/state/spider_fleet.sqlite, refusal_pattern:refusal_address_in_attribute`

### `ml_fleet_checked_acceptance_rate` (fleet_yield, confidence 99/100, `recorded`)
- **Observation:** Live fleet recorded 273 submissions across 489 sources (79 shown, 1 refused, 66 enrichments).
- **Actionable Rule:** Prioritize primary-source documentation, raw SPDX repositories, and literal numeric pricing pages that consistently score above the lane floor.
- **Evidence:** `packages/universal-intel-spiders/state/spider_fleet.sqlite, table:submission_history`

### `ml_monotonic_git_rollback_protection` (continuous_improvement, confidence 85/100, `recorded`)
- **Observation:** Continuous improver recorded 4 kept passes and 1 automatic git rollbacks across 1 campaigns.
- **Actionable Rule:** Always pair headless visual/code probes with automatic git rollback so runtime regressions revert cleanly while keeping verified structural gains.
- **Evidence:** `packages/opencode-continuous-improver/runs, table:iterations, table:lessons_learned`

### `ml_rollback_guard_pass-motion-feel-and-audio` (regression_guard, confidence 85/100, `recorded`)
- **Observation:** Track pass_motion_feel_and_audio triggered automatic rollback: Pass 4 reverted (regression_zero_page_errors): score 78-33; diagnostics=["Fix uncaught page errors: ['Simulated broken shader compile regression']", 'Visual entropy is below floor: add PBR surface variation, richer geometry, and calibrated environment lighting.', 'Edge density is below floor:
- **Actionable Rule:** Run console/page error checks immediately after shader or runtime motion edits and reject any pass with non-zero runtime errors.
- **Evidence:** `packages/opencode-continuous-improver/runs, track:pass_motion_feel_and_audio`

### `ml_winning_track_pass-gameplay-ideas-and-storytelling` (winning_pattern, confidence 85/100, `recorded`)
- **Observation:** High-yield track pass_gameplay_ideas_and_storytelling: Pass 5 improved score 78-89 (composite 116.3-129.5): Added collectible star shards, animated gait/tail kinematics, WASD movement, and telemetry HUD.
- **Actionable Rule:** Sequence silhouette geometry, procedural PBR materials, calibrated lighting, and gameplay telemetry passes in isolated git checkpoints.
- **Evidence:** `packages/opencode-continuous-improver/runs, track:pass_gameplay_ideas_and_storytelling`

### `ml_rag_graph_density_and_feedback` (knowledge_graph_memory, confidence 85/100, `recorded`)
- **Observation:** Hybrid RAG + Graph holds 410 nodes and 709 typed edges across 6 isolated scopes (feedback events: 0).
- **Actionable Rule:** Log retrieval_feedback outcomes after every agent lookup and connect new syntheses via derived_from and newer_than edges to enable bi-temporal lineage.
- **Evidence:** `packages/universal-domain-harness/state/hybrid_rag_graph.sqlite, table:graph_nodes, table:graph_edges`

### `ml_durable_queue_graduation_backlog` (ecosystem_growth, confidence 85/100, `recorded`)
- **Observation:** Durable queue holds 100 queued discovery/integration items with 0 DLQ failures ready for pack or harness graduation.
- **Actionable Rule:** Drain highest-priority queued discoveries into declarative target packs, Relation Atlas entries, or verified skill blueprints on each Stream 16 cycle.
- **Evidence:** `packages/universal-intel-spiders/state/durable_queue.sqlite, table:durable_jobs`
