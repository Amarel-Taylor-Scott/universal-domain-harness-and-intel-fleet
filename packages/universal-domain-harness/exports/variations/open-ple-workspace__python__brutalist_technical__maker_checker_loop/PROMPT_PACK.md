# OpenPLE Long-Horizon Engineering Harness | Python 3.12+ (Stdlib / Data / Automation) | Brutalist Technical | Adversarial Maker != Checker Loop

- **Profile:** `profile_long_horizon_eval` (`open-ple-workspace`)
- **Language Runtime:** `python` (`Python 3.12+ (Stdlib / Data / Automation)`)
- **Style Direction:** `brutalist_technical` (`Brutalist Technical`)
- **Prompt Pack Mode:** `maker_checker_loop` (`Adversarial Maker != Checker Loop`)
- **Objective:** Split work cleanly into a Builder role (writes code/assets from exemplar + grid) and an independent Verifier role (runs headless probes and forces fixes until every check passes).
- **Intel Preflight Endpoint:** `https://intel.teleionlabs.com/mcp` and `https://intel.teleionlabs.com/items.json`

## 1. Visual and Structural Style Direction
High-contrast stark structural framing, exposed telemetry tables, monospace precision callouts, sharp geometric divisions, instant data scanability.

## 2. Preflight Queries (Run Before Generating Code)
- `deterministic build kit manifest`
- `Python stdlib AST verification`
- `Polars DuckDB data processing`
- `NodeGrid parameter bounds`
- `OpenPLE Long-Horizon Engineering Harness PyPI`
- `OpenPLE Long-Horizon Engineering Harness Python`
- `OpenPLE Long-Horizon Engineering Harness Polars`
- `OpenPLE Long-Horizon Engineering Harness DuckDB`
- `OpenPLE Long-Horizon Engineering Harness stdlib`

## 3. Language Build and Test Commands
- Build: `python3 -m py_compile src/*.py`
- Test: `python3 -m unittest discover -s tests -v`

## 4. Mandatory Rules and Idioms
- Never read hidden benchmark verifier or held-out test directories; maintain an airtight blind evaluation firewall.
- Keep all competition workspaces and task data strictly local and private (allow_public_intel: false; zero leakage into public Intel or SaaS corpora).
- Enforce zero hardcoded thresholds via declarative NodeGrids, deterministic replay receipts, and independent Maker != Checker verification before promoting any delivery.
- Prefer Python stdlib first; keep all thresholds and budgets in a declarative *_grid.json.
- Enforce zero hardcoded numeric literals via AST tests and type annotations.

## 5. Automated Headless Verification Gates
- `policy_and_code_probe`
- `numeric_kernel_probe`
