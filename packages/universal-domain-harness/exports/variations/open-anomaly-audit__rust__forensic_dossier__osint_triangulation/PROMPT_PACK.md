# OpenAnomalyAudit Harness | Rust (Cargo / Bevy / Rapier / Polars / WASM) | Forensic Evidentiary Dossier | Compliant OSINT Triangulation Pack

- **Profile:** `profile_spending_anomaly_audit` (`open-anomaly-audit`)
- **Language Runtime:** `rust` (`Rust (Cargo / Bevy / Rapier / Polars / WASM)`)
- **Style Direction:** `forensic_dossier` (`Forensic Evidentiary Dossier`)
- **Prompt Pack Mode:** `osint_triangulation` (`Compliant OSINT Triangulation Pack`)
- **Objective:** Investigate a topic across multiple independent official public APIs, /llms.txt, JSON-LD, and registries, index entities into local Hybrid RAG + Graph, surface conflicts, and enforce strict lead-not-accusation and zero-PII gates.
- **Intel Preflight Endpoint:** `https://intel.teleionlabs.com/mcp` and `https://intel.teleionlabs.com/items.json`

## 1. Visual and Structural Style Direction
Numbered exhibits, primary-source citation offsets, 4-axis analog confidence breakdown (relevance, source, support, permission), explicit non-accusatory investigative-lead header, zero speculation.

## 2. Preflight Queries (Run Before Generating Code)
- `USAspending federal contracts API`
- `Federal Register procurement threshold`
- `Data.gov federal spending open dataset`
- `DuckDB SQLite procurement analytics`
- `OpenAnomalyAudit Harness Rust`
- `OpenAnomalyAudit Harness crates.io`
- `OpenAnomalyAudit Harness Bevy`
- `OpenAnomalyAudit Harness Rapier`
- `OpenAnomalyAudit Harness Polars`

## 3. Language Build and Test Commands
- Build: `cargo build --release`
- Test: `cargo test`

## 4. Mandatory Rules and Idioms
- Run purely reproducible mathematical checks (Benford first-digit MAD, split-purchase clustering below bid ceilings, duplicate vendor-amount-date collisions).
- Explicitly label every flagged anomaly a statistical investigative lead, not proof of wrongdoing.
- Cite exact public dataset IDs and capture dates on every finding and tag every number recorded or modeled.
- Use zero unsafe blocks unless strictly required and audited; enforce clippy clean builds.
- Deserialize every tunable threshold and parameter bound from serde JSON grids with explicit clamping.

## 5. Automated Headless Verification Gates
- `statistical_anomaly_probe`
- `evidence_integrity_probe`
