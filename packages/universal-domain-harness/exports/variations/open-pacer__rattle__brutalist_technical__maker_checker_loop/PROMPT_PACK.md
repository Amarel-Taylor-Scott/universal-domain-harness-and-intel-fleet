# OpenPACER AdaptiveML Harness | Rattle / R (Statistical Data Mining, Audits & Reproducible Analytics) | Brutalist Technical | Adversarial Maker != Checker Loop

- **Profile:** `profile_adaptive_eval` (`open-pacer`)
- **Language Runtime:** `rattle` (`Rattle / R (Statistical Data Mining, Audits & Reproducible Analytics)`)
- **Style Direction:** `brutalist_technical` (`Brutalist Technical`)
- **Prompt Pack Mode:** `maker_checker_loop` (`Adversarial Maker != Checker Loop`)
- **Objective:** Split work cleanly into a Builder role (writes code/assets from exemplar + grid) and an independent Verifier role (runs headless probes and forces fixes until every check passes).
- **Intel Preflight Endpoint:** `https://intel.teleionlabs.com/mcp` and `https://intel.teleionlabs.com/items.json`

## 1. Visual and Structural Style Direction
High-contrast stark structural framing, exposed telemetry tables, monospace precision callouts, sharp geometric divisions, instant data scanability.

## 2. Preflight Queries (Run Before Generating Code)
- `PyPI machine learning evaluation`
- `Polars DuckDB benchmark`
- `deterministic simulation evaluation`
- `Python scientific packages`
- `OpenPACER AdaptiveML Harness Rattle`
- `OpenPACER AdaptiveML Harness CRAN`
- `OpenPACER AdaptiveML Harness R statistics`
- `OpenPACER AdaptiveML Harness data mining`
- `OpenPACER AdaptiveML Harness audit`

## 3. Language Build and Test Commands
- Build: `Rscript -e "parse('src/pipeline.R')"`
- Test: `Rscript src/pipeline.R`

## 4. Mandatory Rules and Idioms
- Run a zero-shot parent headroom pre-gate before spending training compute; skip axes already solved above floor.
- Mint a new model version only when alpha > 0 and weights_sha256 differs from the parent checkpoint.
- Never spend cloud model credits or paid inference without checking provider cost ledgers first.
- Export every Rattle GUI exploration step as a deterministic, seeded R script (`set.seed(...)`) with explicit parameter lists loaded from JSON.
- Label every output table and confidence interval honestly (recorded, benchmark, or modeled) and emit reproducible CSV/JSON receipts.

## 5. Automated Headless Verification Gates
- `numeric_kernel_probe`
- `policy_and_code_probe`
