# OpenStockForensics Harness | SQL / DuckDB / SQLite FTS5 Forensic Analytics | Forensic Evidentiary Dossier | Adversarial Maker != Checker Loop

- **Profile:** `profile_equity_forensics` (`open-stock-forensics`)
- **Language Runtime:** `sql_duckdb` (`SQL / DuckDB / SQLite FTS5 Forensic Analytics`)
- **Style Direction:** `forensic_dossier` (`Forensic Evidentiary Dossier`)
- **Prompt Pack Mode:** `maker_checker_loop` (`Adversarial Maker != Checker Loop`)
- **Objective:** Split work cleanly into a Builder role (writes code/assets from exemplar + grid) and an independent Verifier role (runs headless probes and forces fixes until every check passes).
- **Intel Preflight Endpoint:** `https://intel.teleionlabs.com/mcp` and `https://intel.teleionlabs.com/items.json`

## 1. Visual and Structural Style Direction
Numbered exhibits, primary-source citation offsets, 4-axis analog confidence breakdown (relevance, source, support, permission), explicit non-accusatory investigative-lead header, zero speculation.

## 2. Preflight Queries (Run Before Generating Code)
- `SEC EDGAR public filings API`
- `Federal Register securities compliance`
- `PCAOB audit inspection`
- `FDA enforcement recall`
- `OpenStockForensics Harness DuckDB`
- `OpenStockForensics Harness SQLite`
- `OpenStockForensics Harness FTS5`
- `OpenStockForensics Harness Benford`
- `OpenStockForensics Harness Parquet`

## 3. Language Build and Test Commands
- Build: `duckdb :memory: < src/audit.sql`
- Test: `python3 tests/test_sql_invariants.py`

## 4. Mandatory Rules and Idioms
- Cite exact SEC accession numbers, filing dates, and line-item values verbatim; label ratios recorded vs modeled.
- Present factual filing analysis and investigative leads only; never give personalized investment advice.
- Flag accrual-vs-cash-flow divergence, restatements, related-party transactions, and going-concern clauses deterministically.
- Write deterministic, read-only analytical SQL queries over Parquet/CSV/SQLite tables with explicit date filters and denominator counts.
- Never drop raw source tables; materialize versioned audit views with primary doc_id provenance.

## 5. Automated Headless Verification Gates
- `evidence_integrity_probe`
- `numeric_kernel_probe`
