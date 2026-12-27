# TeleionLabs Harness | Python 3.12+ (Stdlib / Data / Automation) | Plain Operator (SMB Friendly) | Hands-Off Org Brain Connector Pack

- **Profile:** `profile_org_brain_ops` (`teleion-harness`)
- **Language Runtime:** `python` (`Python 3.12+ (Stdlib / Data / Automation)`)
- **Style Direction:** `plain_operator` (`Plain Operator (SMB Friendly)`)
- **Prompt Pack Mode:** `org_brain_connector` (`Hands-Off Org Brain Connector Pack`)
- **Objective:** Equip a customer or operator bot (Grok Bot, Skydive, Claude, Codex) to query Intel and their private Org Brain first, gather/label/summarize operational truth automatically, and stay strictly within privacy bounds.
- **Intel Preflight Endpoint:** `https://intel.teleionlabs.com/mcp` and `https://intel.teleionlabs.com/items.json`

## 1. Visual and Structural Style Direction
Short plain sentences, large readable type, zero jargon, zero em dashes, immediate actionable numbers and one clear next step.

## 2. Preflight Queries (Run Before Generating Code)
- `field service software pricing`
- `Cloudflare pricing limits`
- `small business insurance benchmark`
- `Federal Register business rule`
- `TeleionLabs Harness PyPI`
- `TeleionLabs Harness Python`
- `TeleionLabs Harness Polars`
- `TeleionLabs Harness DuckDB`
- `TeleionLabs Harness stdlib`

## 3. Language Build and Test Commands
- Build: `python3 -m py_compile src/*.py`
- Test: `python3 -m unittest discover -s tests -v`

## 4. Mandatory Rules and Idioms
- Query intel.teleionlabs.com and any authorized private Org Brain before writing code or quoting numbers.
- Put every tunable threshold, timeout, and limit inside a declarative *_grid.json file.
- Never leak personal emails, phone numbers, API keys, or private customer data into public outputs.
- Use plain words, avoid em dashes, label every number as recorded, benchmark, or modeled, and report a 0 to 100 analog confidence score.
- Prefer Python stdlib first; keep all thresholds and budgets in a declarative *_grid.json.
- Enforce zero hardcoded numeric literals via AST tests and type annotations.

## 5. Automated Headless Verification Gates
- `policy_and_code_probe`
