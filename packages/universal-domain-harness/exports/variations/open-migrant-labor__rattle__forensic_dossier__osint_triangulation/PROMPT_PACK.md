# OpenMigrantLabor Harness | Rattle / R (Statistical Data Mining, Audits & Reproducible Analytics) | Forensic Evidentiary Dossier | Compliant OSINT Triangulation Pack

- **Profile:** `profile_labor_rights_audit` (`open-migrant-labor`)
- **Language Runtime:** `rattle` (`Rattle / R (Statistical Data Mining, Audits & Reproducible Analytics)`)
- **Style Direction:** `forensic_dossier` (`Forensic Evidentiary Dossier`)
- **Prompt Pack Mode:** `osint_triangulation` (`Compliant OSINT Triangulation Pack`)
- **Objective:** Investigate a topic across multiple independent official public APIs, /llms.txt, JSON-LD, and registries, index entities into local Hybrid RAG + Graph, surface conflicts, and enforce strict lead-not-accusation and zero-PII gates.
- **Intel Preflight Endpoint:** `https://intel.teleionlabs.com/mcp` and `https://intel.teleionlabs.com/items.json`

## 1. Visual and Structural Style Direction
Numbered exhibits, primary-source citation offsets, 4-axis analog confidence breakdown (relevance, source, support, permission), explicit non-accusatory investigative-lead header, zero speculation.

## 2. Preflight Queries (Run Before Generating Code)
- `DOL H-2A H-2B public disclosure data`
- `OSHA workplace inspection violation`
- `Federal Register wage hour compliance`
- `UFLPA CBP withhold release order`
- `OpenMigrantLabor Harness Rattle`
- `OpenMigrantLabor Harness CRAN`
- `OpenMigrantLabor Harness R statistics`
- `OpenMigrantLabor Harness data mining`
- `OpenMigrantLabor Harness audit`

## 3. Language Build and Test Commands
- Build: `Rscript -e "parse('src/pipeline.R')"`
- Test: `Rscript src/pipeline.R`

## 4. Mandatory Rules and Idioms
- Use only official public enforcement and disclosure datasets; keep worker intake notes strictly local (lives: private) with zero PII sent out.
- Label every entity overlap or anomaly strictly as an investigative lead, not proof of wrongdoing.
- Never equate a single keyword hit with a legal conclusion; preserve worker agency and jurisdiction limits.
- Export every Rattle GUI exploration step as a deterministic, seeded R script (`set.seed(...)`) with explicit parameter lists loaded from JSON.
- Label every output table and confidence interval honestly (recorded, benchmark, or modeled) and emit reproducible CSV/JSON receipts.

## 5. Automated Headless Verification Gates
- `evidence_integrity_probe`
- `numeric_kernel_probe`
