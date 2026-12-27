# OpenOrgClone Harness | Python 3.12+ (Stdlib / Data / Automation) | Plain Operator (SMB Friendly) | Hands-Off Org Brain Connector Pack

- **Profile:** `profile_org_clone` (`open-orgclone`)
- **Language Runtime:** `python` (`Python 3.12+ (Stdlib / Data / Automation)`)
- **Style Direction:** `plain_operator` (`Plain Operator (SMB Friendly)`)
- **Prompt Pack Mode:** `org_brain_connector` (`Hands-Off Org Brain Connector Pack`)
- **Objective:** Equip a customer or operator bot (Grok Bot, Skydive, Claude, Codex) to query Intel and their private Org Brain first, gather/label/summarize operational truth automatically, and stay strictly within privacy bounds.
- **Intel Preflight Endpoint:** `https://intel.teleionlabs.com/mcp` and `https://intel.teleionlabs.com/items.json`

## 1. Visual and Structural Style Direction
Short plain sentences, large readable type, zero jargon, zero em dashes, immediate actionable numbers and one clear next step.

## 2. Preflight Queries (Run Before Generating Code)
- `field service software pricing`
- `small business accounting pricing`
- `small business insurance benchmark`
- `appointment booking pricing`
- `OpenOrgClone Harness PyPI`
- `OpenOrgClone Harness Python`
- `OpenOrgClone Harness Polars`
- `OpenOrgClone Harness DuckDB`
- `OpenOrgClone Harness stdlib`

## 3. Language Build and Test Commands
- Build: `python3 -m py_compile src/*.py`
- Test: `python3 -m unittest discover -s tests -v`

## 4. Mandatory Rules and Idioms
- Keep simulated or emulated companies strictly labeled as test fixtures; never count synthetic clones as live customers.
- Enforce strict tenant scope isolation so zero records, counts, or vectors cross between companies.
- Measure real day-1 task completion and conflict resolution across realistic industry scenarios.
- Prefer Python stdlib first; keep all thresholds and budgets in a declarative *_grid.json.
- Enforce zero hardcoded numeric literals via AST tests and type annotations.

## 5. Automated Headless Verification Gates
- `policy_and_code_probe`
- `numeric_kernel_probe`
