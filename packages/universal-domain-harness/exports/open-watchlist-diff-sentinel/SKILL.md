---
name: open-watchlist-diff-sentinel
description: Long-horizon temporal monitoring harness that parks waiting leads (dockets, pricing pages, filings, FOIA clocks, local folders) in status=watching, computes periodic SHA-256 diffs, records bi-temporal superseded_by evidence, and automatically re-opens cases when facts change.
---

# OpenWatchlistDiffSentinel Multi-Week SHA-256 Event Re-Opener Harness (`open-watchlist-diff-sentinel`)

Long-horizon temporal monitoring harness that parks waiting leads (dockets, pricing pages, filings, FOIA clocks, local folders) in status=watching, computes periodic SHA-256 diffs, records bi-temporal superseded_by evidence, and automatically re-opens cases when facts change.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-watchlist-diff-sentinel --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`investigation_persistence_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-watchlist-diff-sentinel --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Strictly obey robots.txt and rate limits; never attempt auth, WAF, or CAPTCHA bypasses.
- Record every observed change as an immutable SHA-256 exhibit linked via superseded_by without deleting prior snapshots.
