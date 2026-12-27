---
name: multi-lens-relation-explorer
description: Map any technical topic across 8 relational lenses (similar, systems, ideas, measurements, adjacent, tangential, opposite, complementary) and persist typed edges into the Directory Atlas.
version: 1.9.0
provenance_tag: recorded
generated_at: 2026-12-27T07:31:06Z
grounded_learnings_count: 1
---

# multi-lens-relation-explorer

Map any technical topic across 8 relational lenses (similar, systems, ideas, measurements, adjacent, tangential, opposite, complementary) and persist typed edges into the Directory Atlas.

Grounded against live local telemetry on 2026-12-27: 386 fleet submissions, 414 RAG graph nodes, 4 kept / 1 reverted improver passes, 150 queued graduation jobs.

## When To Use

Use when scouting unfamiliar industries, searching for architectural opposites and tangential cross-domain mechanisms, or refreshing the interactive Directory Atlas.

## Execution Steps

1. Invoke harness_cli.py explore-relations with the target topic and category to populate all 8 relational lenses without cross-lens duplicates.
2. Ensure systems, measurements, tangential bridges, and opposite architectural inversions all receive grounded entries.
3. Persist typed graph edges into hybrid_rag_graph.sqlite under scope relation_atlas.
4. Rebuild the Markdown, JSON, and interactive HTML Directory Atlas via harness_cli.py build-directories.
5. Verify the manifest and dossiers using relation_directory_probe.

## Empirical Failure Anti-Patterns

- **ml_durable_queue_graduation_backlog** (recorded, confidence 85): Durable queue holds 150 queued discovery/integration items with 0 DLQ failures ready for pack or harness graduation. Mitigation: Drain highest-priority queued discoveries into declarative target packs, Relation Atlas entries, or verified skill blueprints on each Stream 16 cycle.

## Verification Gate

Run these deterministic verification commands before marking work complete:

```bash
python3 packages/universal-domain-harness/src/harness_cli.py build-directories
python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-relation-atlas --target packages/universal-domain-harness/directories/directory_manifest.json --out /tmp/atlas_verify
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
