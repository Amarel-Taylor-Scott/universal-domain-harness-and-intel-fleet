# OpenBenchmarkArena Harness | Julia (High-Performance Scientific & Numerical Simulation) | Brutalist Technical | Adversarial Maker != Checker Loop

- **Profile:** `profile_benchmark_arena` (`open-benchmark-arena`)
- **Language Runtime:** `julia` (`Julia (High-Performance Scientific & Numerical Simulation)`)
- **Style Direction:** `brutalist_technical` (`Brutalist Technical`)
- **Prompt Pack Mode:** `maker_checker_loop` (`Adversarial Maker != Checker Loop`)
- **Objective:** Split work cleanly into a Builder role (writes code/assets from exemplar + grid) and an independent Verifier role (runs headless probes and forces fixes until every check passes).
- **Intel Preflight Endpoint:** `https://intel.teleionlabs.com/mcp` and `https://intel.teleionlabs.com/items.json`

## 1. Visual and Structural Style Direction
High-contrast stark structural framing, exposed telemetry tables, monospace precision callouts, sharp geometric divisions, instant data scanability.

## 2. Preflight Queries (Run Before Generating Code)
- `deterministic evaluation harness benchmark`
- `LLM evaluation harness metrics`
- `reproducible benchmark replay kit`
- `statistical confidence comparison`
- `OpenBenchmarkArena Harness Julia`
- `OpenBenchmarkArena Harness DifferentialEquations`
- `OpenBenchmarkArena Harness simulation`
- `OpenBenchmarkArena Harness numerical`
- `OpenBenchmarkArena Harness physics`

## 3. Language Build and Test Commands
- Build: `julia --project=. -e 'using Pkg; Pkg.instantiate()'`
- Test: `julia --project=. test/runtests.jl`

## 4. Mandatory Rules and Idioms
- Lock identical visible inputs, seeds, and scoring rubrics across every arm in a shootout and record input SHA-256 hashes.
- Report raw pass counts, denominators, error rates, latency, and cost separately; never cherry-pick or drop failed cases after the fact.
- Tag all metrics recorded or benchmark and keep synthetic fixtures strictly labeled as fixtures.
- Seed all RNG streams explicitly and enforce finite stability and conservation drift checks across runs.
- Load solver tolerances, timesteps, and physical constants strictly from JSON settings grids.

## 5. Automated Headless Verification Gates
- `numeric_kernel_probe`
- `evidence_integrity_probe`
