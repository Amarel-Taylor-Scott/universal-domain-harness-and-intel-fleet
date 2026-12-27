---
name: contamination-free-benchmark-author
description: Design, de-contaminate, and audit deterministic evaluation suites with SHA-256 public_dev vs sealed_heldout split isolation, benign twins, objective oracles, and zero answer leaks.
version: 1.9.0
provenance_tag: recorded
generated_at: 2026-12-27T07:31:06Z
grounded_learnings_count: 1
---

# contamination-free-benchmark-author

Design, de-contaminate, and audit deterministic evaluation suites with SHA-256 public_dev vs sealed_heldout split isolation, benign twins, objective oracles, and zero answer leaks.

Grounded against live local telemetry on 2026-12-27: 386 fleet submissions, 414 RAG graph nodes, 4 kept / 1 reverted improver passes, 150 queued graduation jobs.

## When To Use

Use when building new agent benchmarks, verifying held-out evaluation splits, auditing against shortcut gaming, or publishing reproducible leaderboard receipts.

## Execution Steps

1. Author tasks under schema universal.benchmark_suite_manifest.v1 with unique task IDs and explicit provenance tags (recorded, benchmark, modeled, or synthetic_fixture).
2. Partition tasks into public_dev and sealed_heldout splits and check normalized SHA-256 prompt hashes for zero cross-split collisions.
3. Include matched benign-twin / negative-control items meeting benchmark_min_benign_twin_ratio so constant-refusal or constant-flag strategies fail.
4. Attach an objective deterministic_oracle to every task and scan visible_prompt fields to verify zero leaked expected answers.
5. Run benchmark_suite_audit_probe and report raw exact counts alongside analog 0-100 scores.

## Empirical Failure Anti-Patterns

- **ml_refusal_page_missing_words** (recorded, confidence 94): Observed 9 refusal/precheck failures matching 'does not say enough'. Mitigation: Ground every claim sentence in literal phrases printed on the fetched public backing page, and map GitHub blob URLs to raw.githubusercontent.com before local word-overlap evaluation.

## Verification Gate

Run these deterministic verification commands before marking work complete:

```bash
python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-benchmark-creator --target <manifest.json> --out /tmp/bench_audit
```

## Append-Only Evolution Log

- `2026-12-27` (v1): Synthesized/updated from `8aef71c9810d` with 2 empirical anti-patterns (recorded).
- `2026-12-27` (v2): Synthesized/updated from `399dd292b3bf` with 1 empirical anti-patterns (recorded).
- `2026-12-27` (v3): Synthesized/updated from `bea277afe56a` with 1 empirical anti-patterns (recorded).
- `2026-12-27` (v4): Synthesized/updated from `dcdc6fec6bc6` with 1 empirical anti-patterns (recorded).
- `2026-12-27` (v5): Synthesized/updated from `e45d21ce1bed` with 1 empirical anti-patterns (recorded).
- `2026-12-27` (v6): Synthesized/updated from `4b8c71f3ecef` with 1 empirical anti-patterns (recorded).
- `2026-12-27` (v7): Synthesized/updated from `a8941e98949b` with 1 empirical anti-patterns (recorded).
- `2026-12-27` (v8): Synthesized/updated from `24090e57fb2a` with 1 empirical anti-patterns (recorded).
- `2026-12-27` (v9): Synthesized/updated from `fa9b261d0b75` with 1 empirical anti-patterns (recorded).
