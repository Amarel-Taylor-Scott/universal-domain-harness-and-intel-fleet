# OpenEcosystemIntegrator Harness | Zig (Zero-Overhead Systems, Parsers & WASM Tooling) | Brutalist Technical | New System and Project Onboarding Pack

- **Profile:** `profile_ecosystem_integrator` (`open-ecosystem-integrator`)
- **Language Runtime:** `zig` (`Zig (Zero-Overhead Systems, Parsers & WASM Tooling)`)
- **Style Direction:** `brutalist_technical` (`Brutalist Technical`)
- **Prompt Pack Mode:** `new_system_adapter` (`New System and Project Onboarding Pack`)
- **Objective:** Evaluate a newly released open-source tool, public API, dataset, or internal project, verify SPDX license and contracts, generate a declarative target pack and grid-governed adapter, and register it into the swarm and RAG graph.
- **Intel Preflight Endpoint:** `https://intel.teleionlabs.com/mcp` and `https://intel.teleionlabs.com/items.json`

## 1. Visual and Structural Style Direction
High-contrast stark structural framing, exposed telemetry tables, monospace precision callouts, sharp geometric divisions, instant data scanability.

## 2. Preflight Queries (Run Before Generating Code)
- `Model Context Protocol MCP server`
- `GitHub trending open source releases`
- `PyPI npm crates.io packages`
- `deterministic build kit DAG`
- `OpenEcosystemIntegrator Harness Zig`
- `OpenEcosystemIntegrator Harness WASM`
- `OpenEcosystemIntegrator Harness systems`
- `OpenEcosystemIntegrator Harness CLI`
- `OpenEcosystemIntegrator Harness parser`

## 3. Language Build and Test Commands
- Build: `zig build -Doptimize=ReleaseFast`
- Test: `zig build test`

## 4. Mandatory Rules and Idioms
- Verify SPDX license compatibility, primary API contract, and rate limits before proposing a new adapter.
- Generate strictly declarative JSON target packs and zero-hardcoded-value adapter stubs; never overwrite existing production files.
- Use explicit allocators, zero hidden allocations, and deterministic bounds checking on every input buffer.
- Load runtime capacities and timeouts strictly from declarative JSON configuration grids.

## 5. Automated Headless Verification Gates
- `policy_and_code_probe`
- `numeric_kernel_probe`
