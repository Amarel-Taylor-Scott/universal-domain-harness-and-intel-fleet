# OpenFOIAFraud Harness | Rust (Cargo / Bevy / Rapier / Polars / WASM) | Forensic Evidentiary Dossier | Compliant OSINT Triangulation Pack

- **Profile:** `profile_foia_anomaly_audit` (`open-foia-fraud`)
- **Language Runtime:** `rust` (`Rust (Cargo / Bevy / Rapier / Polars / WASM)`)
- **Style Direction:** `forensic_dossier` (`Forensic Evidentiary Dossier`)
- **Prompt Pack Mode:** `osint_triangulation` (`Compliant OSINT Triangulation Pack`)
- **Objective:** Investigate a topic across multiple independent official public APIs, /llms.txt, JSON-LD, and registries, index entities into local Hybrid RAG + Graph, surface conflicts, and enforce strict lead-not-accusation and zero-PII gates.
- **Intel Preflight Endpoint:** `https://intel.teleionlabs.com/mcp` and `https://intel.teleionlabs.com/items.json`

## 1. Visual and Structural Style Direction
Numbered exhibits, primary-source citation offsets, 4-axis analog confidence breakdown (relevance, source, support, permission), explicit non-accusatory investigative-lead header, zero speculation.

## 2. Preflight Queries (Run Before Generating Code)
- `USAspending federal contracts API`
- `Federal Register procurement rule`
- `Data.gov open dataset procurement`
- `FOIA statutory deadline fee waiver`
- `OpenFOIAFraud Harness Rust`
- `OpenFOIAFraud Harness crates.io`
- `OpenFOIAFraud Harness Bevy`
- `OpenFOIAFraud Harness Rapier`
- `OpenFOIAFraud Harness Polars`

## 3. Language Build and Test Commands
- Build: `cargo build --release`
- Test: `cargo test`

## 4. Mandatory Rules and Idioms
- Scope FOIA requests tightly by agency, custodian, date range, and record type to meet 5 U.S.C. 552 and fee-waiver criteria.
- Run deterministic mathematical screens (Benford first-digit divergence, split-purchase bid-threshold clustering, shared vendor addresses, debarment matches).
- Explicitly label every anomaly an investigative lead, not proof of fraud or wrongdoing.
- Use zero unsafe blocks unless strictly required and audited; enforce clippy clean builds.
- Deserialize every tunable threshold and parameter bound from serde JSON grids with explicit clamping.

## 5. Automated Headless Verification Gates
- `evidence_integrity_probe`
- `numeric_kernel_probe`
