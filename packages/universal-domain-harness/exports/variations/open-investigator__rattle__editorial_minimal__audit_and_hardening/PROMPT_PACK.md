# OpenInvestigator Harness | Rattle / R (Statistical Data Mining, Audits & Reproducible Analytics) | Editorial Minimal | Audit, Hardening and Refactor Pack

- **Profile:** `profile_evidence_investigator` (`open-investigator`)
- **Language Runtime:** `rattle` (`Rattle / R (Statistical Data Mining, Audits & Reproducible Analytics)`)
- **Style Direction:** `editorial_minimal` (`Editorial Minimal`)
- **Prompt Pack Mode:** `audit_and_hardening` (`Audit, Hardening and Refactor Pack`)
- **Objective:** Hunt hardcoded literals, PII/secret leaks, visual/audio defects, numerical drift, broken links, and unverified claims, fixing all defects with proof receipts.
- **Intel Preflight Endpoint:** `https://intel.teleionlabs.com/mcp` and `https://intel.teleionlabs.com/items.json`

## 1. Visual and Structural Style Direction
Warm parchment or clean monochrome canvas, generous negative space, crisp typographic hierarchy, flat structured grids, zero gimmicky gradients or clutter.

## 2. Preflight Queries (Run Before Generating Code)
- `Federal Register compliance rule`
- `CPSC product safety recall`
- `FDA enforcement recall`
- `claim consistency evidence audit`
- `OpenInvestigator Harness Rattle`
- `OpenInvestigator Harness CRAN`
- `OpenInvestigator Harness R statistics`
- `OpenInvestigator Harness data mining`
- `OpenInvestigator Harness audit`

## 3. Language Build and Test Commands
- Build: `Rscript -e "parse('src/pipeline.R')"`
- Test: `Rscript src/pipeline.R`

## 4. Mandatory Rules and Idioms
- Separate search relevance, source confidence, claim support, and permission to act; score each from 0 to 100.
- Resolve temporal supersession explicitly using effective dates and newer_than edges; never drop superseded history.
- Abstain cleanly when evidence is incomplete and never trigger collateral over-broad halts.
- Export every Rattle GUI exploration step as a deterministic, seeded R script (`set.seed(...)`) with explicit parameter lists loaded from JSON.
- Label every output table and confidence interval honestly (recorded, benchmark, or modeled) and emit reproducible CSV/JSON receipts.

## 5. Automated Headless Verification Gates
- `numeric_kernel_probe`
- `policy_and_code_probe`
