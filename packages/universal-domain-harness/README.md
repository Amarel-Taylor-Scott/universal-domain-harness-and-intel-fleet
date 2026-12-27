# Universal Domain Harness Engine

One domain-agnostic, zero-hardcoded-values 6-stage harness kernel powering **28 specialized retrieval-first, headless-verified harnesses** across **12 language runtimes**, **10 visual/output styles**, and **8 prompt-pack modes** (**26,880 deterministic combinations**), with a built-in **self-improving Hybrid RAG + Typed Graph store**, **10 real headless verifier probes**, a **live GitHub harness & active fork scout**, and a **12-tool stdio MCP server**.

## All 28 Specialized Harness Packs (`config/harness_profiles_grid.json`)

- **Core & Creative (6):** `teleion-harness`, `open-threejs`, `open-gamedesign`, `open-3ddesign`, `open-motion`, `open-sim`
- **Project & Media Systems (8):** `open-cpp-cinema`, `open-investigator`, `open-media-remix`, `open-secguard`, `open-orgclone`, `open-pacer`, `open-vault`, `open-procforge`
- **DueCare, Public Records, Statistical Audits, Investigation & OSINT (11):** `open-duecare`, `open-migrant-labor`, `open-stock-forensics`, `open-case-investigation`, `open-foia`, `open-anomaly-audit`, `open-supplychain-audit`, `open-municipal-watch`, `open-consumer-safety`, `open-osint-harvester`, `open-ecosystem-integrator`
- **Long-Horizon Engineering, Fork Scouting & Benchmark Arenas (3):** `open-ple-workspace` *(strictly private local blind-verifier mode)*, `open-harness-fork-scout`, `open-benchmark-arena`

## Quick Commands

```bash
# List all 28 profiles and 26,880 variation axes
python3 src/harness_cli.py list-profiles
python3 src/harness_cli.py list-axes

# Live GitHub search for custom harnesses + active forks (indexed into local Hybrid RAG + Graph)
python3 src/harness_cli.py scout-forks --task "coding agent harness MCP" --scope harness_forks --out runs/fork_scout

# Export all 28 drop-in kits and 28 curated showcase variations
python3 src/harness_cli.py emit-dropins
python3 src/harness_cli.py export-variations

# Run all conformance gates and unit tests
python3 -m unittest discover -s tests -v

# Start the 12-tool JSON-RPC 2.0 stdio MCP server
python3 src/mcp_server.py
```
