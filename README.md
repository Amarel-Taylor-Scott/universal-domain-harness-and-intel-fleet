# Universal Domain Harness, Persistent Intel Spider Fleet & OpenCode Continuous Improver

A zero-paid-model, retrieval-first, headless-verified autonomous engineering, intelligence gathering, meta-learning, media-to-3D reconstruction, and continuous improvement platform grounded on [intel.teleionlabs.com](https://intel.teleionlabs.com).

## Architecture at a Glance

| Package | Purpose | Key Verified Scale (Recorded) |
|---|---|---|
| `packages/universal-domain-harness` | Retrieval-first 6-stage domain harness kernel, variation compiler, local Hybrid RAG + Typed Graph (SQLite WAL), 8-lens Relation Atlas, 4-tier DB + Governance stack, Meta-Learning & Skill Factory, Jagged-Frontier Rubric Engine, Audio-as-Code Synthesis, Stream-Clipping / Video-to-3D / Video-to-Three.js Engine, Persistent Multi-Hop Investigator v2 (SQLite WAL frontier + ACH competing hypotheses + watchlist auto-reopen + stateless wakeup compiler), Spatiotemporal 5W1H World-State & Question-Lattice Engine (Who/What/Where/When/Why/How at every UTC moment + bilocation/Haversine travel conflict detection + 48-task 12-industry real-case benchmark compiler), and 14 Frontier Systems & Persistence Probes | `102` specialized harnesses, `97,920` variations (`12` languages x `10` styles x `8` prompt packs), `42` stdio MCP tools, `30` headless verification probes, `1,000+` searchable Directory Atlas cards |
| `packages/universal-intel-spiders` | Polite, robots-aware, `flock`-guarded persistent spider fleet with SQLite WAL deduplication, durable job queue, local grounding gate, closed-loop meta-governance + meta-learning streams, automated GitHub/Drive sync, live sandbox chaos restore drills, 28-case Self-Testing Harness Arena, live Hybrid RAG NDCG/MRR/Recall Benchmark, and Persistent Investigator Watchdog | `21` persistent spider lanes, `22` `systemd --user` timers, `56` target packs, `320` cataloged public search engines & API hubs, `380+` live verified submissions to `intel.teleionlabs.com` |
| `packages/opencode-continuous-improver` | Native OpenCode fork overlay + verified upstream `agent.ts` patch providing git-checkpointed, monotonic headless-verified continuous improvement, adversarial multi-hop investigation, and 5W1H chronology forensics with automatic rollback and adaptive track pivoting | `23` native primary OpenCode agents (`surface-polisher`, `continuous-investigator`, `continuous-improver`, `lateral-ideator`, `benchmark-architect`, `peer-reviewer`, `db-rag-architect`, `rule-hierarchy-enforcer`, `meta-skill-synthesizer`, `jagged-frontier-pusher`, `media-to-3d-reconstructor`, `audio-code-and-release-ops`, `pricebook-and-cost-auditor`, `formal-hardware-and-rig-engineer`, `a11y-migration-and-chaos-sre`, `supply-chain-edge-ci-guard`, `sql-crypto-and-geo-auditor`, `voice-eval-and-protocol-architect`, `iac-ledger-and-urdf-guard`, `ir-stats-and-kernel-prover`, `redteam-hypothesis-falsifier`, `watchlist-case-gatekeeper`, `spatiotemporal-5w1h-analyst`), `23` declarative track profiles |

## Core Engineering Invariants (Mechanically Enforced)

1. **Zero Hardcoded Magic Values (`ZeroHardcodedValuesAstGate`):** Operational Python modules under `src/` may only contain canonical mathematical identities `{0, 1, -1, 0.0, 1.0}`. Every threshold, byte cap, timeout, resolution, and weight is resolved from declarative bounded `NodeGrid` JSON files with runtime clamping and boundary auto-expansion.
2. **Domain-Agnostic Primitives (`DomainAgnosticNamingGate`):** Filenames, `schema_id`s, and Python classes/functions use universal systems concepts rather than single-industry names; concrete domains live purely in declarative JSON data.
3. **Maker != Checker Verification:** Every builder, reconstructor, spider, and synthesizer is gated by objective headless probes (`web_visual_probe`, `mesh_asset_probe`, `media_stream_probe`, `benchmark_suite_audit_probe`, `database_and_governance_probe`, `meta_artifact_and_skill_probe`, `media_to_spatial_probe`, and 9 more).
4. **Zero-Deletion & Bi-Temporal Lineage:** Historical evidence is never silently deleted. Evolving facts use explicit `newer_than` supersession edges and `disagrees_with` conflict surfacing inside scope-isolated SQLite WAL stores, and generated `SKILL.md` packages preserve an **Append-Only Evolution Log**.
5. **Privacy & Plain-Prose Hygiene:** Automated scanners reject emails, API keys, private tokens, and em dashes across generated docs, skills, manifests, and public feeds.

## Quickstart & Verification

```bash
# Run all 29 conformance & unit tests across all 3 packages
python3 -m unittest discover -s packages/universal-domain-harness/tests -v
python3 -m unittest discover -s packages/universal-intel-spiders/tests -v
python3 -m unittest discover -s packages/opencode-continuous-improver/tests -v

# List all 102 specialized harnesses and 97,920 variation axes
python3 packages/universal-domain-harness/src/harness_cli.py list-profiles
python3 packages/universal-domain-harness/src/harness_cli.py list-axes

# Run the deterministic Meta-Learning, Skill Synthesis & Field-Guide Factory
python3 packages/universal-domain-harness/src/harness_cli.py extract-meta-learnings
python3 packages/universal-domain-harness/src/harness_cli.py synthesize-skills
python3 packages/universal-domain-harness/src/harness_cli.py forge-intel-text

# Pull live intel.teleionlabs.com routines, rubrics & zero-bit gaps to push the Jagged Frontier
python3 packages/universal-domain-harness/src/harness_cli.py push-jagged-frontier

# Run Stream Clipping (9:16 vertical MP4) or Video-to-3D (glTF 2.0 + WebGL2 + Three.js ESM)
python3 packages/universal-domain-harness/src/harness_cli.py clip-stream --target input.mp4 --out /tmp/clips
python3 packages/universal-domain-harness/src/harness_cli.py video-to-3d --target input.mp4 --out /tmp/spatial_3d

# Start the 42-tool JSON-RPC 2.0 stdio MCP server
python3 packages/universal-domain-harness/src/mcp_server.py
```

## Included Public Artifacts & Feeds

- **Master Operations & Architecture Manual:** `docs/ARCHITECTURE_AND_OPERATIONS_MANUAL.md`
- **Verified Live Intel JSONL Feed (for `POST https://intel.teleionlabs.com/feeds`):** `graph/items.jsonl`
- **6 Synthesized Executable `SKILL.md` Packages:** `packages/universal-domain-harness/generated_artifacts/skills/`
- **4 Grounded Technical Field Guides:** `packages/universal-domain-harness/generated_artifacts/field_guides/`
- **Jagged Frontier Rubric Report, Playbook & 16-Task Benchmark Suite v2:** `packages/universal-domain-harness/generated_artifacts/jagged_frontier/`
- **48-Task, 12-Industry Real-Case & Public-Transcript 5W1H Benchmark Suite:** `packages/universal-domain-harness/generated_artifacts/real_case_benchmarks/`
- **102 Ready-to-Use Drop-In Agent Kits (`AGENTS.md`, `CLAUDE.md`, `SKILL.md`, `cursor_rule.mdc`, `mcp_config.json`):** `packages/universal-domain-harness/exports/`
- **1,000+ Card Browsable Directory Atlas:** `packages/universal-domain-harness/directories/INDEX.md` and `index.html`

## License

MIT License (see `LICENSE`).
