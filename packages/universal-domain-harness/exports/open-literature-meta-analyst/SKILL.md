---
name: open-literature-meta-analyst
description: Systematic technical and scientific literature synthesis harness querying OpenAlex, arXiv, Crossref, and PubMed to triangulate primary empirical studies, surface failed replications via disagrees_with, and prevent cherry-picking.
---

# OpenLiteratureMetaAnalyst Primary Study & Replication Synthesis Harness (`open-literature-meta-analyst`)

Systematic technical and scientific literature synthesis harness querying OpenAlex, arXiv, Crossref, and PubMed to triangulate primary empirical studies, surface failed replications via disagrees_with, and prevent cherry-picking.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-literature-meta-analyst --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`investigation_persistence_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-literature-meta-analyst --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Verify every cited paper via primary DOI/arXiv/OpenAlex records and explicitly search for failed replications or opposite results.
- Separate empirical recorded sample sizes from author extrapolations.
