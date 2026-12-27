# OpenCaseInvestigation Harness | Python 3.12+ (Stdlib / Data / Automation) | Forensic Evidentiary Dossier | Audit, Hardening and Refactor Pack

- **Profile:** `profile_case_investigation` (`open-case-investigation`)
- **Language Runtime:** `python` (`Python 3.12+ (Stdlib / Data / Automation)`)
- **Style Direction:** `forensic_dossier` (`Forensic Evidentiary Dossier`)
- **Prompt Pack Mode:** `audit_and_hardening` (`Audit, Hardening and Refactor Pack`)
- **Objective:** Hunt hardcoded literals, PII/secret leaks, visual/audio defects, numerical drift, broken links, and unverified claims, fixing all defects with proof receipts.
- **Intel Preflight Endpoint:** `https://intel.teleionlabs.com/mcp` and `https://intel.teleionlabs.com/items.json`

## 1. Visual and Structural Style Direction
Numbered exhibits, primary-source citation offsets, 4-axis analog confidence breakdown (relevance, source, support, permission), explicit non-accusatory investigative-lead header, zero speculation.

## 2. Preflight Queries (Run Before Generating Code)
- `Federal Register workplace protection rule`
- `OSHA safety filing deadline`
- `statutory administrative filing procedure`
- `evidence binder verification`
- `OpenCaseInvestigation Harness PyPI`
- `OpenCaseInvestigation Harness Python`
- `OpenCaseInvestigation Harness Polars`
- `OpenCaseInvestigation Harness DuckDB`
- `OpenCaseInvestigation Harness stdlib`

## 3. Language Build and Test Commands
- Build: `python3 -m py_compile src/*.py`
- Test: `python3 -m unittest discover -s tests -v`

## 4. Mandatory Rules and Idioms
- Operate strictly in local private mode (allow_public_intel: false); never upload private identities, emails, phone numbers, or confidential case files to public APIs.
- Enforce calibrated non-over-halt checks so unrelated safe operations are never disrupted.
- Document exact statutory filing deadlines, agency routing rules, and exhibit-to-claim offsets with primary citations.
- Prefer Python stdlib first; keep all thresholds and budgets in a declarative *_grid.json.
- Enforce zero hardcoded numeric literals via AST tests and type annotations.

## 5. Automated Headless Verification Gates
- `evidence_integrity_probe`
- `policy_and_code_probe`
