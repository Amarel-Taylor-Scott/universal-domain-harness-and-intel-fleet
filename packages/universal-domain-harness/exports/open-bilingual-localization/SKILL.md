---
name: open-bilingual-localization
description: Bilingual and multi-market localization harness (English/Spanish trade SOPs, Spanish prompt marketplaces, cross-border remittance guides) verifying 100% key parity, placeholder preservation, numeric fidelity, glossary compliance, and UI expansion budgets.
---

# OpenBilingualLocalization Parity, Glossary & UI Expansion-Budget Harness (`open-bilingual-localization`)

Bilingual and multi-market localization harness (English/Spanish trade SOPs, Spanish prompt marketplaces, cross-border remittance guides) verifying 100% key parity, placeholder preservation, numeric fidelity, glossary compliance, and UI expansion budgets.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-bilingual-localization --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`eligibility_and_localization_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-bilingual-localization --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Verify every format placeholder ({var}) and numeric/currency value is preserved identically across all target locales.
- Enforce text-expansion ceilings (<= 1.45x) and domain glossary consistency so captions and buttons never clip.
