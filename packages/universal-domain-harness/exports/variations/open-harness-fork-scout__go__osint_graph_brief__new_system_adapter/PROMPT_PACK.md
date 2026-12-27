# OpenHarnessForkScout Harness | Go 1.23+ (Concurrent Spiders, CLI, Static Services) | OSINT Triangulation and Graph Brief | New System and Project Onboarding Pack

- **Profile:** `profile_harness_fork_scout` (`open-harness-fork-scout`)
- **Language Runtime:** `go` (`Go 1.23+ (Concurrent Spiders, CLI, Static Services)`)
- **Style Direction:** `osint_graph_brief` (`OSINT Triangulation and Graph Brief`)
- **Prompt Pack Mode:** `new_system_adapter` (`New System and Project Onboarding Pack`)
- **Objective:** Evaluate a newly released open-source tool, public API, dataset, or internal project, verify SPDX license and contracts, generate a declarative target pack and grid-governed adapter, and register it into the swarm and RAG graph.
- **Intel Preflight Endpoint:** `https://intel.teleionlabs.com/mcp` and `https://intel.teleionlabs.com/items.json`

## 1. Visual and Structural Style Direction
Entity-relationship tables, multi-source triangulation matrix, chronological supersession timeline (newer_than), conflict callouts (disagrees_with), and reproducible query provenance.

## 2. Preflight Queries (Run Before Generating Code)
- `coding agent harness MCP`
- `open source AI agent CLI`
- `Model Context Protocol server`
- `Three.js Babylon Godot agent skills`
- `OpenHarnessForkScout Harness Go`
- `OpenHarnessForkScout Harness concurrency`
- `OpenHarnessForkScout Harness CLI`
- `OpenHarnessForkScout Harness HTTP`
- `OpenHarnessForkScout Harness SQLite`

## 3. Language Build and Test Commands
- Build: `go build ./...`
- Test: `go test -race ./...`

## 4. Mandatory Rules and Idioms
- Filter candidate harnesses and forks strictly by verified SPDX license, recent push activity, and real divergence beyond upstream.
- Record parent-to-fork built_on edges and peer alternative_to edges inside the local Hybrid RAG + Graph store.
- Reject lure repositories, unmaintained clones, and non-permissive code before recommending adoption.
- Use context.Context timeouts, per-host rate limiters, and race-tested concurrency (`go test -race`).
- Load every retry, concurrency, and timeout setting from a declarative JSON grid.

## 5. Automated Headless Verification Gates
- `harness_fork_audit_probe`
- `policy_and_code_probe`
