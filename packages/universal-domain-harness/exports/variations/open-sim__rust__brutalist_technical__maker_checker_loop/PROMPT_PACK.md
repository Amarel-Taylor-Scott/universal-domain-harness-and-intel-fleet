# OpenSimulation Harness | Rust (Cargo / Bevy / Rapier / Polars / WASM) | Brutalist Technical | Adversarial Maker != Checker Loop

- **Profile:** `profile_numerical_sim` (`open-sim`)
- **Language Runtime:** `rust` (`Rust (Cargo / Bevy / Rapier / Polars / WASM)`)
- **Style Direction:** `brutalist_technical` (`Brutalist Technical`)
- **Prompt Pack Mode:** `maker_checker_loop` (`Adversarial Maker != Checker Loop`)
- **Objective:** Split work cleanly into a Builder role (writes code/assets from exemplar + grid) and an independent Verifier role (runs headless probes and forces fixes until every check passes).
- **Intel Preflight Endpoint:** `https://intel.teleionlabs.com/mcp` and `https://intel.teleionlabs.com/items.json`

## 1. Visual and Structural Style Direction
High-contrast stark structural framing, exposed telemetry tables, monospace precision callouts, sharp geometric divisions, instant data scanability.

## 2. Preflight Queries (Run Before Generating Code)
- `physics simulation MuJoCo Rapier`
- `USGS seismic measurement`
- `agent simulation Mesa`
- `fluid simulation WebGL2`
- `OpenSimulation Harness Rust`
- `OpenSimulation Harness crates.io`
- `OpenSimulation Harness Bevy`
- `OpenSimulation Harness Rapier`
- `OpenSimulation Harness Polars`

## 3. Language Build and Test Commands
- Build: `cargo build --release`
- Test: `cargo test`

## 4. Mandatory Rules and Idioms
- Retrieve empirical physical constants or public measurement feeds first and tag every parameter recorded, benchmark, or modeled.
- Keep every timestep, damping, boundary, and solver parameter in a declarative simulation_grid.json.
- Prove deterministic bit-exact replay across identical seeds, finite non-NaN state trajectories, and conservation invariants within declared drift bounds.
- Use zero unsafe blocks unless strictly required and audited; enforce clippy clean builds.
- Deserialize every tunable threshold and parameter bound from serde JSON grids with explicit clamping.

## 5. Automated Headless Verification Gates
- `numeric_kernel_probe`
- `policy_and_code_probe`
