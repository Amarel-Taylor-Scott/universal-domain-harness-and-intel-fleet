# OpenFOIA Public Records Harness | Python 3.12+ (Stdlib / Data / Automation) | Editorial Minimal | Full System Bootstrap Pack

- **Profile:** `profile_public_records_foia` (`open-foia`)
- **Language Runtime:** `python` (`Python 3.12+ (Stdlib / Data / Automation)`)
- **Style Direction:** `editorial_minimal` (`Editorial Minimal`)
- **Prompt Pack Mode:** `system_bootstrap` (`Full System Bootstrap Pack`)
- **Objective:** Establish complete repository rules, Intel preflight steps, declarative grid layout, headless verification loop, and writeback standards for an entire project.
- **Intel Preflight Endpoint:** `https://intel.teleionlabs.com/mcp` and `https://intel.teleionlabs.com/items.json`

## 1. Visual and Structural Style Direction
Warm parchment or clean monochrome canvas, generous negative space, crisp typographic hierarchy, flat structured grids, zero gimmicky gradients or clutter.

## 2. Preflight Queries (Run Before Generating Code)
- `FOIA 5 U.S.C. 552 public records`
- `Federal Register agency FOIA regulation`
- `Data.gov federal open dataset`
- `MuckRock public records reading room`
- `OpenFOIA Public Records Harness PyPI`
- `OpenFOIA Public Records Harness Python`
- `OpenFOIA Public Records Harness Polars`
- `OpenFOIA Public Records Harness DuckDB`
- `OpenFOIA Public Records Harness stdlib`

## 3. Language Build and Test Commands
- Build: `python3 -m py_compile src/*.py`
- Test: `python3 -m unittest discover -s tests -v`

## 4. Mandatory Rules and Idioms
- Keep FOIA purely focused on lawful public-records access and government transparency, separate from investigative anomaly scoring.
- Scope every request tightly by agency, office/custodian, exact date range, and record class to avoid overbroad rejections.
- Include statutory authority (5 U.S.C. 552 or state open-records act), explicit fee-waiver or fee-cap wording, and statutory response-clock tracking.
- Prefer Python stdlib first; keep all thresholds and budgets in a declarative *_grid.json.
- Enforce zero hardcoded numeric literals via AST tests and type annotations.

## 5. Automated Headless Verification Gates
- `public_records_request_probe`
- `policy_and_code_probe`
