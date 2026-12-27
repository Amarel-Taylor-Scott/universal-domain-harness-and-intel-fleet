---
name: iterative-visual-surface-polisher
description: Iteratively upgrade low-poly interactive 3D scenes, shaders, and web apps across geometry, PBR materials, lighting, motion, and gameplay tracks with headless visual probing and automatic git rollback.
version: 1.9.0
provenance_tag: recorded
generated_at: 2026-12-27T07:31:06Z
grounded_learnings_count: 2
---

# iterative-visual-surface-polisher

Iteratively upgrade low-poly interactive 3D scenes, shaders, and web apps across geometry, PBR materials, lighting, motion, and gameplay tracks with headless visual probing and automatic git rollback.

Grounded against live local telemetry on 2026-12-27: 386 fleet submissions, 414 RAG graph nodes, 4 kept / 1 reverted improver passes, 150 queued graduation jobs.

## When To Use

Use when persistently polishing a 3D interactive scene, game prototype, or visual web app across multiple focused passes without allowing silent visual or runtime regressions.

## Execution Steps

1. Initialize a clean git checkpoint and record the Pass 0 baseline using headless web_visual_probe (entropy, edge density, dynamic range, luminance, and zero console/page errors).
2. Select the next improvement track adaptively using select_next_track_adaptive so stalled tracks yield automatically to higher-yield tracks.
3. Apply one focused, cohesive upgrade (for example silhouettes, procedural PBR textures, ACES tone mapping + PMREM IBL, kinematics, or gameplay HUD).
4. Re-run headless web_visual_probe and enforce monotonic keep/revert gating: immediately run git rollback if page errors appear or composite quality regresses.
5. Append the kept or reverted lesson to improvement_ledger.sqlite and render a before/after progression contact sheet.

## Empirical Failure Anti-Patterns

- **ml_refusal_page_missing_words** (recorded): Ground every claim sentence in literal phrases printed on the fetched public backing page, and map GitHub blob URLs to raw.githubusercontent.com before local word-overlap evaluation.
- **ml_refusal_short_length_bounds** (recorded): Clamp the short summary field strictly below 110 characters via sanitize_plain_prose and guarantee a non-empty plain-text title and body before precheck.

## Verification Gate

Run these deterministic verification commands before marking work complete:

```bash
python3 -m unittest discover -s packages/opencode-continuous-improver/tests -v
python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-gamedesign --target <scene.html> --out /tmp/scene_probe
```

## Append-Only Evolution Log

- `2026-12-27` (v1): Synthesized/updated from `8aef71c9810d` with 2 empirical anti-patterns (recorded).
- `2026-12-27` (v2): Synthesized/updated from `399dd292b3bf` with 2 empirical anti-patterns (recorded).
- `2026-12-27` (v3): Synthesized/updated from `bea277afe56a` with 2 empirical anti-patterns (recorded).
- `2026-12-27` (v4): Synthesized/updated from `dcdc6fec6bc6` with 2 empirical anti-patterns (recorded).
- `2026-12-27` (v5): Synthesized/updated from `e45d21ce1bed` with 2 empirical anti-patterns (recorded).
- `2026-12-27` (v6): Synthesized/updated from `4b8c71f3ecef` with 2 empirical anti-patterns (recorded).
- `2026-12-27` (v7): Synthesized/updated from `a8941e98949b` with 2 empirical anti-patterns (recorded).
- `2026-12-27` (v8): Synthesized/updated from `24090e57fb2a` with 2 empirical anti-patterns (recorded).
- `2026-12-27` (v9): Synthesized/updated from `fa9b261d0b75` with 2 empirical anti-patterns (recorded).
