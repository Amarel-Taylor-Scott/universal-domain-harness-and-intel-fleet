# 8-Lens Relation Dossier: Hybrid FTS5 vector search and typed knowledge graphs

- **Category:** Search & Memory
- **Generated (UTC):** `2026-12-27T03:08:24Z`
- **Lenses Covered:** `7 / 8`
- **Total Discovered Entries:** `27` (persisted `27` typed edges into Hybrid RAG + Graph)

## Similar & Homologs (`similar` -> edge `similar_to`)

_Direct equivalents, competing implementations, peer libraries, forks, and drop-in alternatives solving the same core problem._

- **[OpenOSINTHarvester Harness](file://packages/universal-domain-harness/exports/open-osint-harvester/AGENTS.md)** (`harness`, `local_inventory`, `recorded`, confidence `85/100`): Compliant, transparent multi-engine OSINT research and scraping harness combining 133 public search engines, /llms.txt, sitemap.xml, JSON-LD, and local hybrid RAG+graph indexing.
- **[OpenHarnessForkScout Harness](file://packages/universal-domain-harness/exports/open-harness-fork-scout/AGENTS.md)** (`harness`, `local_inventory`, `recorded`, confidence `85/100`): Discovers, compares, and audits open-source agent harnesses, actively diverged GitHub forks, MCP server toolkits, and prompt-pack ecosystems, indexing parent-to-fork built_on and alternative_to edges into local Hybrid RAG + Graph.
- **[OpenDueCare Harness](file://packages/universal-domain-harness/exports/open-duecare/AGENTS.md)** (`harness`, `local_inventory`, `recorded`, confidence `85/100`): DueCare adapter, evidence-review, and harm-flag audit harness compatible with duecare-eval-public (jev-typed, chat-messages, jsonl-batch).
- **[OpenRelationAtlas Directory & Lateral Explorer Harness](file://packages/universal-domain-harness/exports/open-relation-atlas/AGENTS.md)** (`harness`, `local_inventory`, `recorded`, confidence `85/100`): Multi-perspective directory builder and lateral discovery harness that maps any topic across 8 explicit relational lenses (similar, systems, ideas, measurements, adjacent, tangential, opposite, complementary), persists typed graph edges, and generates browsable Markdown, JSON, and HTML directories.
- **[Cloudflare Vectorize vector database pricing and dimensions](https://developers.cloudflare.com/vectorize/platform/pricing/)** (`fact`, `local_inventory`, `recorded`, confidence `92/100`): Verified fleet submission (shown, score 92) via stream_01_static_pricing_diff.
- **[Improving Wage Protections for the Temporary and Permanent Employment of Certain Foreign Nationals in the United States](https://www.federalregister.gov/api/v1/documents/2026-25225.json)** (`fact`, `local_inventory`, `recorded`, confidence `75/100`): Verified fleet submission (shown, score 75) via stream_09_federated_search_investigator.

## Concrete Systems & Runtimes (`systems` -> edge `implemented_by`)

_Runnable software systems, engines, protocols, harnesses, APIs, CLI tools, and production open-source codebases._

- **[Wikidata search and query service](https://query.wikidata.org/sparql)** (`engine`, `local_inventory`, `recorded`, confidence `85/100`): Public where to search index (catalog_only, json) covering knowledge graph, sparql, facts.
- **[OpenGameDesign Harness](file://packages/universal-domain-harness/exports/open-gamedesign/AGENTS.md)** (`harness`, `local_inventory`, `recorded`, confidence `85/100`): Multi-engine game design and prototyping harness (Godot, Babylon.js, PixiJS, Phaser, Bevy, Three.js) enforcing deterministic seeded reachability, game-feel telemetry, Web Audio synthesis, and zero runtime errors.
- **Hacker News Algolia Search** (`engine`, `local_rag`, `recorded`, confidence `70/100`): 
- **npm Registry Search API** (`engine`, `local_rag`, `recorded`, confidence `70/100`): 
- **[williamliu-ai/fidx (6 stars, NOASSERTION)](https://github.com/williamliu-ai/fidx)** (`repository`, `github_repos`, `recorded`, confidence `85/100`): Local AI search engine for your files and agents , hybrid BM25 + vector semantic search (RAG) in one SQLite file. Millisecond queries, CPU-only, offline, no LLM in the query path. Language: Python. License: NOASSERTION.
- **[key/the-space-memory (2 stars, MIT)](https://github.com/key/the-space-memory)** (`repository`, `github_repos`, `recorded`, confidence `85/100`): A cross-workspace knowledge search engine built in Rust. Indexes Markdown documents across multiple workspaces and provides hybrid search combining FTS5 full-text search with vector semantic search (ruri-v3-30m, 256-dim). Language: Rust. License: MIT.

## Ideas, Principles & Papers (`ideas` -> edge `conceptualizes`)

_Underlying algorithms, mental models, architectural principles, RFCs, design theories, and peer-reviewed research papers._

- No entries recorded for this lens yet.

## Measurements, Benchmarks & Rubrics (`measurements` -> edge `measured_by`)

_Quantitative metrics, evaluation harnesses, public datasets, SLAs, physical invariants, verification probes, and scoring rubrics._

- **[Evidence Integrity Probe](file://packages/universal-domain-harness/src/verifiers.py)** (`verifier`, `local_inventory`, `recorded`, confidence `85/100`): Headless Maker != Checker verification measurement probe 'evidence_integrity_probe' for automated benchmark evaluation (DueCare adapter, evidence-review, and harm-flag audit harness compatible with duecare-eval-public (jev-typed, chat-messages, jsonl-batch).).
- **[Harness Fork Audit Probe](file://packages/universal-domain-harness/src/verifiers.py)** (`verifier`, `local_inventory`, `recorded`, confidence `85/100`): Headless Maker != Checker verification measurement probe 'harness_fork_audit_probe' for automated benchmark evaluation (Discovers, compares, and audits open-source agent harnesses, actively diverged GitHub forks, MCP server toolkits, and prompt-pack ecosystems, indexing parent-to-fork built_on and alternative_to edges into local Hybrid RAG + Graph.).
- **[Relation Directory Probe](file://packages/universal-domain-harness/src/verifiers.py)** (`verifier`, `local_inventory`, `recorded`, confidence `85/100`): Headless Maker != Checker verification measurement probe 'relation_directory_probe' for automated benchmark evaluation (Multi-perspective directory builder and lateral discovery harness that maps any topic across 8 explicit relational lenses (similar, systems, ideas, measurements, adjacent, tangential, opposite, complementary), persists typed graph edges, and generates browsable Markdown, JSON, and HTML directories.).
- **[Web Visual Probe](file://packages/universal-domain-harness/src/verifiers.py)** (`verifier`, `local_inventory`, `recorded`, confidence `85/100`): Headless Maker != Checker verification measurement probe 'web_visual_probe' for automated benchmark evaluation (Retrieval-first Three.js and WebGL/WebGPU rendering harness pulling breaking changes, MIT iterated exemplars, and CC0 HDRI/PBR assets, verified via headless Chromium visual metrics.).
- **[Grid Metric Axis: rag_vector_hash_dims](file://packages/universal-domain-harness/config/harness_kernel_grid.json)** (`metric`, `local_inventory`, `recorded`, confidence `70/100`): Bounded integer_range evaluation metric and measurement threshold: low=64, active=192, high=512.
- **[Grid Metric Axis: rag_vector_weight](file://packages/universal-domain-harness/config/harness_kernel_grid.json)** (`metric`, `local_inventory`, `recorded`, confidence `70/100`): Bounded float_range evaluation metric and measurement threshold: low=0.1, active=0.35, high=0.85.

## Adjacent Workflows & Neighbors (`adjacent` -> edge `adjacent_to`)

_Immediate upstream inputs, downstream consumers, sibling subsystems, and integration surfaces one hop away._

- **[GitHub issue and pull request search](https://api.github.com/search/issues)** (`engine`, `local_inventory`, `recorded`, confidence `85/100`): Public where to search index (catalog_only, json) covering github, code, rest, search.
- **[Stream 09 Federated Search Investigator](file://packages/universal-intel-spiders/config/spider_targets_grid.json)** (`spider`, `local_inventory`, `recorded`, confidence `85/100`): Runs multi-hop federated search across 133 cataloged public search engines (38 live keyless JSON/XML adapters) driven by /wanted.json, /todo.json, and all 12 target packs.
- **[Stream 11 Ecosystem Integrator](file://packages/universal-intel-spiders/config/spider_targets_grid.json)** (`spider`, `local_inventory`, `recorded`, confidence `85/100`): Discovers newly emerging public tools, MCP servers, packages, and local workspace projects/ideas, enqueues them into the durable SQLite WAL queue, emits schema-valid integration proposals, and promotes verified public findings.

## Tangential & Cross-Domain Bridges (`tangential` -> edge `tangential_to`)

_Structurally isomorphic mechanisms from unrelated industries and sciences that solve an analogous mathematical or operational problem._

- **[Faceted Library Classification (Ranganathan Colon Classification) -> Multi-Lens Knowledge Graphs](https://en.wikipedia.org/wiki/Faceted_classification)** (`bridge`, `cross_domain_bridges`, `modeled`, confidence `85/100`): Library & Information Science (1933 Faceted Classification) -> Hybrid FTS5 + Vector + Typed Graph Retrieval and Multi-Perspective Directories: Instead of forcing every artifact into one rigid folder hierarchy, faceted classification indexes each item along orthogonal relations (entity, mechanism, metric, context, contrast) so novel cross-cuts emerge dynamically. Measurement: Recall@K, Mean Reciprocal Rank (MRR), conflict surfacing rate, and stale-node supersession latency.
- **[Optimal Foraging Theory (Information Foraging) -> Adaptive Multi-Stream Web Spiders](https://en.wikipedia.org/wiki/Information_foraging)** (`bridge`, `cross_domain_bridges`, `modeled`, confidence `85/100`): Behavioral Ecology & HCI Information Foraging Theory -> Polite Multi-Stream Crawlers and Autonomous Demand-Driven Discovery Fleets: Just as organisms switch patches when marginal energy intake drops below travel cost, an autotuned spider fleet reallocates crawl budget toward high-acceptance sources and retires noisy patches based on marginal yield. Measurement: Checker acceptance rate (%), novel bits per 100 fetches, duplicate skip ratio, and bytes per verified fact.

## Opposites, Inversions & Contrarians (`opposite` -> edge `opposite_of`)

_Direct architectural inversions, competing philosophies, trade-off opposites, counter-patterns, and adversarial stress tests._

- **[Dense Neural Embedding RAG (Black-Box Cosine Similarity) vs. Deterministic Symbolic SQL + Exact Lexical Index + Explicit Conflict/Supersession Graph (Zero-LLM Retrieval)](https://en.wikipedia.org/wiki/Neuro-symbolic_AI)** (`inversion`, `inversion_pairs`, `modeled`, confidence `85/100`): Opposite: Deterministic Symbolic SQL + Exact Lexical Index + Explicit Conflict/Supersession Graph (Zero-LLM Retrieval). Why: Pure dense embeddings smoothly blur dates, numbers, negations, and contradictory facts; deterministic symbolic indexes plus explicit newer_than and disagrees_with edges preserve exact figures, auditability, and $0 inference cost. Wins when: Pricing tables, legal deadlines, statutory citations, code symbols, and compliance records where one wrong digit invalidates the answer. Compare via: Exact numeric fidelity (%), contradiction detection rate, query latency (ms), and per-query compute cost ($).
- **[Active Pull-Based HTML Web Scraping & Browser Crawling vs. Structured Bulk Data Dumps, Official Open APIs, RSS/Atom Feeds, and Event Webhooks](https://en.wikipedia.org/wiki/Open_data)** (`inversion`, `inversion_pairs`, `modeled`, confidence `85/100`): Opposite: Structured Bulk Data Dumps, Official Open APIs, RSS/Atom Feeds, and Event Webhooks. Why: HTML scraping is brittle against markup churn and triggers rate limits; structured official bulk exports and syndicated feeds deliver higher completeness, cleaner licensing, and near-zero bandwidth waste. Wins when: Government registries (SEC EDGAR, USAspending, Federal Register, FOIA logs), GitHub releases, and scientific indexes (OpenAlex, Crossref). Compare via: Schema breakage rate per quarter, bytes fetched per verified record, HTTP 429/403 refusal ratio, and data freshness lag.

## Complementary Force Multipliers (`complementary` -> edge `complements`)

_Pairings, verification layers, monitoring substrates, and lineage upgrades that multiply reliability or output quality._

- **[Policy And Code Probe](file://packages/universal-domain-harness/src/verifiers.py)** (`verifier`, `local_inventory`, `recorded`, confidence `85/100`): Headless Maker != Checker verification measurement probe 'policy_and_code_probe' for automated benchmark evaluation (Retrieval-first business and engineering harness backed by public Intel and private Org Brains with zero-hardcoded AST, privacy, and plain-word verification.).
- **[sherwinvishesh/Vectorized-Markdown (0 stars, Apache-2.0)](https://github.com/sherwinvishesh/Vectorized-Markdown)** (`repository`, `github_repos`, `recorded`, confidence `85/100`): Verified retrieval and drift-proof editing for Markdown knowledge bases via hybrid search, content anchors, and MCP. Language: Rust. License: Apache-2.0.
