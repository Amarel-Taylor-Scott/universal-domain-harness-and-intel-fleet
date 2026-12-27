# OpenOSINTHarvester Harness | Python 3.12+ (Stdlib / Data / Automation) | OSINT Triangulation and Graph Brief | Compliant OSINT Triangulation Pack

- **Profile:** `profile_osint_harvester` (`open-osint-harvester`)
- **Language Runtime:** `python` (`Python 3.12+ (Stdlib / Data / Automation)`)
- **Style Direction:** `osint_graph_brief` (`OSINT Triangulation and Graph Brief`)
- **Prompt Pack Mode:** `osint_triangulation` (`Compliant OSINT Triangulation Pack`)
- **Objective:** Investigate a topic across multiple independent official public APIs, /llms.txt, JSON-LD, and registries, index entities into local Hybrid RAG + Graph, surface conflicts, and enforce strict lead-not-accusation and zero-PII gates.
- **Intel Preflight Endpoint:** `https://intel.teleionlabs.com/mcp` and `https://intel.teleionlabs.com/items.json`

## 1. Visual and Structural Style Direction
Entity-relationship tables, multi-source triangulation matrix, chronological supersession timeline (newer_than), conflict callouts (disagrees_with), and reproducible query provenance.

## 2. Preflight Queries (Run Before Generating Code)
- `polite web collection robots.txt`
- `llms.txt documentation index`
- `Data.gov open data search`
- `Playwright browser automation release`
- `OpenOSINTHarvester Harness PyPI`
- `OpenOSINTHarvester Harness Python`
- `OpenOSINTHarvester Harness Polars`
- `OpenOSINTHarvester Harness DuckDB`
- `OpenOSINTHarvester Harness stdlib`

## 3. Language Build and Test Commands
- Build: `python3 -m py_compile src/*.py`
- Test: `python3 -m unittest discover -s tests -v`

## 4. Mandatory Rules and Idioms
- Use transparent User-Agent, obey robots.txt, pace per host, and never attempt CAPTCHA, WAF, or login-wall bypasses.
- Triangulate public claims across at least two independent primary origins and index entities into the local Hybrid RAG + Graph store.
- Never scrape or publish private personal profiles, emails, phone numbers, or social-group posts.
- Prefer Python stdlib first; keep all thresholds and budgets in a declarative *_grid.json.
- Enforce zero hardcoded numeric literals via AST tests and type annotations.

## 5. Automated Headless Verification Gates
- `evidence_integrity_probe`
- `policy_and_code_probe`
