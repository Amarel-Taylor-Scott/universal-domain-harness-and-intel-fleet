---
name: open-stock-forensics
description: Primary-filing equity and corporate governance forensics harness auditing SEC EDGAR 10-K/10-Q/8-K/Form 4 filings, accrual gaps, and debt walls (factual analysis only, not investment advice).
---

# OpenStockForensics Harness (`open-stock-forensics`)

Primary-filing equity and corporate governance forensics harness auditing SEC EDGAR 10-K/10-Q/8-K/Form 4 filings, accrual gaps, and debt walls (factual analysis only, not investment advice).

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-stock-forensics --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`evidence_integrity_probe`, `numeric_kernel_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-stock-forensics --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Cite exact SEC accession numbers, filing dates, and line-item values verbatim; label ratios recorded vs modeled.
- Present factual filing analysis and investigative leads only; never give personalized investment advice.
- Flag accrual-vs-cash-flow divergence, restatements, related-party transactions, and going-concern clauses deterministically.
