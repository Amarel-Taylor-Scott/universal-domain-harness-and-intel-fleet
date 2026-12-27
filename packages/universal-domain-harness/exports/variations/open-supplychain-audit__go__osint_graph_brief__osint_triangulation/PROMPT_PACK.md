# OpenSupplyChainAudit Harness | Go 1.23+ (Concurrent Spiders, CLI, Static Services) | OSINT Triangulation and Graph Brief | Compliant OSINT Triangulation Pack

- **Profile:** `profile_supplychain_audit` (`open-supplychain-audit`)
- **Language Runtime:** `go` (`Go 1.23+ (Concurrent Spiders, CLI, Static Services)`)
- **Style Direction:** `osint_graph_brief` (`OSINT Triangulation and Graph Brief`)
- **Prompt Pack Mode:** `osint_triangulation` (`Compliant OSINT Triangulation Pack`)
- **Objective:** Investigate a topic across multiple independent official public APIs, /llms.txt, JSON-LD, and registries, index entities into local Hybrid RAG + Graph, surface conflicts, and enforce strict lead-not-accusation and zero-PII gates.
- **Intel Preflight Endpoint:** `https://intel.teleionlabs.com/mcp` and `https://intel.teleionlabs.com/items.json`

## 1. Visual and Structural Style Direction
Entity-relationship tables, multi-source triangulation matrix, chronological supersession timeline (newer_than), conflict callouts (disagrees_with), and reproducible query provenance.

## 2. Preflight Queries (Run Before Generating Code)
- `Federal Register trade sanctions rule`
- `EPA Envirofacts compliance data`
- `CPSC product safety recall`
- `OpenCorporates public registry`
- `OpenSupplyChainAudit Harness Go`
- `OpenSupplyChainAudit Harness concurrency`
- `OpenSupplyChainAudit Harness CLI`
- `OpenSupplyChainAudit Harness HTTP`
- `OpenSupplyChainAudit Harness SQLite`

## 3. Language Build and Test Commands
- Build: `go build ./...`
- Test: `go test -race ./...`

## 4. Mandatory Rules and Idioms
- Resolve corporate entities strictly from official registry IDs, addresses, and filings; record provenance on every graph edge.
- Surface conflicts with disagrees_with edges and retire stale registrations with newer_than edges without deleting history.
- Use context.Context timeouts, per-host rate limiters, and race-tested concurrency (`go test -race`).
- Load every retry, concurrency, and timeout setting from a declarative JSON grid.

## 5. Automated Headless Verification Gates
- `evidence_integrity_probe`
- `numeric_kernel_probe`
