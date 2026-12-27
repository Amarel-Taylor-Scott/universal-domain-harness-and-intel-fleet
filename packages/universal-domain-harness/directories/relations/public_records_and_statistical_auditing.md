# 8-Lens Relation Dossier: Public records FOIA transparency and statistical anomaly auditing

- **Category:** Public Integrity & Audits
- **Generated (UTC):** `2026-12-27T03:08:39Z`
- **Lenses Covered:** `7 / 8`
- **Total Discovered Entries:** `26` (persisted `26` typed edges into Hybrid RAG + Graph)

## Similar & Homologs (`similar` -> edge `similar_to`)

_Direct equivalents, competing implementations, peer libraries, forks, and drop-in alternatives solving the same core problem._

- **[OpenFOIA Public Records Harness](file://packages/universal-domain-harness/exports/open-foia/AGENTS.md)** (`harness`, `local_inventory`, `recorded`, confidence `85/100`): Dedicated public-records and government transparency harness for drafting narrowly scoped federal FOIA (5 U.S.C. 552) and state open-records requests, fee waivers, and statutory deadline tracking.
- **[OpenAnomalyAudit Harness](file://packages/universal-domain-harness/exports/open-anomaly-audit/AGENTS.md)** (`harness`, `local_inventory`, `recorded`, confidence `85/100`): Deterministic statistical and accounting anomaly screening harness over public contracts, grants, checkbooks, and ledgers using Benford's Law, split-threshold clustering, and duplicate detection.
- **[TeleionLabs Harness](file://packages/universal-domain-harness/exports/teleion-harness/AGENTS.md)** (`harness`, `local_inventory`, `recorded`, confidence `85/100`): Retrieval-first business and engineering harness backed by public Intel and private Org Brains with zero-hardcoded AST, privacy, and plain-word verification.
- **[OpenInvestigator Harness](file://packages/universal-domain-harness/exports/open-investigator/AGENTS.md)** (`harness`, `local_inventory`, `recorded`, confidence `85/100`): Multi-record evidence synthesis, temporal supersession, claim consistency, and calibrated OPSEC non-over-halt investigation harness.
- **[OpenDueCare Harness](file://packages/universal-domain-harness/exports/open-duecare/AGENTS.md)** (`harness`, `local_inventory`, `recorded`, confidence `85/100`): DueCare adapter, evidence-review, and harm-flag audit harness compatible with duecare-eval-public (jev-typed, chat-messages, jsonl-batch).
- **[OpenMigrantLabor Harness](file://packages/universal-domain-harness/exports/open-migrant-labor/AGENTS.md)** (`harness`, `local_inventory`, `recorded`, confidence `85/100`): Public-record migrant work, recruitment fee, and labor-compliance investigation harness cross-linking DOL OFLC, WHD, OSHA, and CBP public disclosures.

## Concrete Systems & Runtimes (`systems` -> edge `implemented_by`)

_Runnable software systems, engines, protocols, harnesses, APIs, CLI tools, and production open-source codebases._

- **[OpenOSINTHarvester Harness](file://packages/universal-domain-harness/exports/open-osint-harvester/AGENTS.md)** (`harness`, `local_inventory`, `recorded`, confidence `85/100`): Compliant, transparent multi-engine OSINT research and scraping harness combining 133 public search engines, /llms.txt, sitemap.xml, JSON-LD, and local hybrid RAG+graph indexing.
- **[Open-Meteo Weather and Climate API](https://api.open-meteo.com/v1/forecast)** (`engine`, `local_inventory`, `recorded`, confidence `85/100`): Public geophysical data index (catalog_only, json) covering simulation, trades, agriculture, construction.
- **[OpenGameDesign Harness](file://packages/universal-domain-harness/exports/open-gamedesign/AGENTS.md)** (`harness`, `local_inventory`, `recorded`, confidence `85/100`): Multi-engine game design and prototyping harness (Godot, Babylon.js, PixiJS, Phaser, Bevy, Three.js) enforcing deterministic seeded reachability, game-feel telemetry, Web Audio synthesis, and zero runtime errors.
- **[Zenodo records search](https://zenodo.org/api/records)** (`engine`, `local_rag`, `recorded`, confidence `70/100`): Public where to search index (catalog_only, json) covering datasets, papers, doi.

## Ideas, Principles & Papers (`ideas` -> edge `conceptualizes`)

_Underlying algorithms, mental models, architectural principles, RFCs, design theories, and peer-reviewed research papers._

- No entries recorded for this lens yet.

## Measurements, Benchmarks & Rubrics (`measurements` -> edge `measured_by`)

_Quantitative metrics, evaluation harnesses, public datasets, SLAs, physical invariants, verification probes, and scoring rubrics._

- **[Public Records Request Probe](file://packages/universal-domain-harness/src/verifiers.py)** (`verifier`, `local_inventory`, `recorded`, confidence `85/100`): Headless Maker != Checker verification measurement probe 'public_records_request_probe' for automated benchmark evaluation (Dedicated public-records and government transparency harness for drafting narrowly scoped federal FOIA (5 U.S.C. 552) and state open-records requests, fee waivers, and statutory deadline tracking.).
- **[Statistical Anomaly Probe](file://packages/universal-domain-harness/src/verifiers.py)** (`verifier`, `local_inventory`, `recorded`, confidence `85/100`): Headless Maker != Checker verification measurement probe 'statistical_anomaly_probe' for automated benchmark evaluation (Deterministic statistical and accounting anomaly screening harness over public contracts, grants, checkbooks, and ledgers using Benford's Law, split-threshold clustering, and duplicate detection.).
- **[Policy And Code Probe](file://packages/universal-domain-harness/src/verifiers.py)** (`verifier`, `local_inventory`, `recorded`, confidence `85/100`): Headless Maker != Checker verification measurement probe 'policy_and_code_probe' for automated benchmark evaluation (Retrieval-first business and engineering harness backed by public Intel and private Org Brains with zero-hardcoded AST, privacy, and plain-word verification.).
- **[Evidence Integrity Probe](file://packages/universal-domain-harness/src/verifiers.py)** (`verifier`, `local_inventory`, `recorded`, confidence `85/100`): Headless Maker != Checker verification measurement probe 'evidence_integrity_probe' for automated benchmark evaluation (DueCare adapter, evidence-review, and harm-flag audit harness compatible with duecare-eval-public (jev-typed, chat-messages, jsonl-batch).).
- **[Web Visual Probe](file://packages/universal-domain-harness/src/verifiers.py)** (`verifier`, `local_inventory`, `recorded`, confidence `85/100`): Headless Maker != Checker verification measurement probe 'web_visual_probe' for automated benchmark evaluation (Retrieval-first Three.js and WebGL/WebGPU rendering harness pulling breaking changes, MIT iterated exemplars, and CC0 HDRI/PBR assets, verified via headless Chromium visual metrics.).
- **[Grid Metric Axis: min_foia_word_count](file://packages/universal-domain-harness/config/harness_kernel_grid.json)** (`metric`, `local_inventory`, `recorded`, confidence `70/100`): Bounded integer_range evaluation metric and measurement threshold: low=25, active=45, high=300.

## Adjacent Workflows & Neighbors (`adjacent` -> edge `adjacent_to`)

_Immediate upstream inputs, downstream consumers, sibling subsystems, and integration surfaces one hop away._

- **[Stream 11 Ecosystem Integrator](file://packages/universal-intel-spiders/config/spider_targets_grid.json)** (`spider`, `local_inventory`, `recorded`, confidence `85/100`): Discovers newly emerging public tools, MCP servers, packages, and local workspace projects/ideas, enqueues them into the durable SQLite WAL queue, emits schema-valid integration proposals, and promotes verified public findings.
- **[GitHub issue and pull request search](https://api.github.com/search/issues)** (`engine`, `local_inventory`, `recorded`, confidence `85/100`): Public where to search index (catalog_only, json) covering github, code, rest, search.
- **[Wikidata search and query service](https://query.wikidata.org/sparql)** (`engine`, `local_inventory`, `recorded`, confidence `85/100`): Public where to search index (catalog_only, json) covering knowledge graph, sparql, facts.
- **[Three.js Official Website and Showcase](https://threejs.org/)** (`engine`, `local_inventory`, `recorded`, confidence `85/100`): Public 3d website index (catalog_only, html) covering 3d, webgl, webgpu, rendering.

## Tangential & Cross-Domain Bridges (`tangential` -> edge `tangential_to`)

_Structurally isomorphic mechanisms from unrelated industries and sciences that solve an analogous mathematical or operational problem._

- **[Adaptive Immune Negative Selection -> Statistical Anomaly & Integrity Auditing](https://en.wikipedia.org/wiki/Receiver_operating_characteristic)** (`bridge`, `cross_domain_bridges`, `modeled`, confidence `85/100`): Immunology & Signal Detection Theory (Neyman-Pearson) -> Public Procurement Screening, Prompt-Injection Guards, and Financial Forensics: Distinguishing baseline self-distributions (Benford first-digit curves, normal vendor cadence) from non-self anomalies separates investigative triage signals from legal proof using explicit false-positive / false-negative ROC tradeoffs. Measurement: Benford MAD, Precision-Recall AUC, false-discovery rate, and citation coverage ratio.
- **[Double-Entry Accounting & Conservation Laws -> Deterministic Verification Receipts](https://en.wikipedia.org/wiki/Symplectic_integrator)** (`bridge`, `cross_domain_bridges`, `modeled`, confidence `85/100`): Renaissance Double-Entry Bookkeeping & Hamiltonian Mechanics -> Reproducible Software Benchmarks, Symplectic Solvers, and Content Provenance Ledgers: Every state transition must conserve an invariant (debits equal credits; total Hamiltonian energy drift bounded; input SHA-256 matches output artifact SHA-256) so silent corruption becomes mathematically detectable. Measurement: Max invariant drift, SHA-256 replay determinism rate (%), and ledger balance residual.

## Opposites, Inversions & Contrarians (`opposite` -> edge `opposite_of`)

_Direct architectural inversions, competing philosophies, trade-off opposites, counter-patterns, and adversarial stress tests._

- **[Proprietary Black-Box Risk Scoring & Opaque ML Classifiers vs. Transparent Rule-Based Public Audit Trails with Raw Source Citations and Explicit Lead Disclaimers](https://en.wikipedia.org/wiki/Reproducibility)** (`inversion`, `inversion_pairs`, `modeled`, confidence `85/100`): Opposite: Transparent Rule-Based Public Audit Trails with Raw Source Citations and Explicit Lead Disclaimers. Why: Opaque risk scores cannot withstand legal, journalistic, or regulatory scrutiny and invite false-accusation liability; transparent statistical screens tied to primary public records can be independently reproduced by anyone. Wins when: Public-interest journalism, FOIA litigation, compliance audits, and human-in-the-loop investigative triage. Compare via: Independent reproducibility rate (%), primary-source citation coverage (%), and explainability audit score.
- **[Active Pull-Based HTML Web Scraping & Browser Crawling vs. Structured Bulk Data Dumps, Official Open APIs, RSS/Atom Feeds, and Event Webhooks](https://en.wikipedia.org/wiki/Open_data)** (`inversion`, `inversion_pairs`, `modeled`, confidence `85/100`): Opposite: Structured Bulk Data Dumps, Official Open APIs, RSS/Atom Feeds, and Event Webhooks. Why: HTML scraping is brittle against markup churn and triggers rate limits; structured official bulk exports and syndicated feeds deliver higher completeness, cleaner licensing, and near-zero bandwidth waste. Wins when: Government registries (SEC EDGAR, USAspending, Federal Register, FOIA logs), GitHub releases, and scientific indexes (OpenAlex, Crossref). Compare via: Schema breakage rate per quarter, bytes fetched per verified record, HTTP 429/403 refusal ratio, and data freshness lag.

## Complementary Force Multipliers (`complementary` -> edge `complements`)

_Pairings, verification layers, monitoring substrates, and lineage upgrades that multiply reliability or output quality._

- **GitLab Public Projects Search API** (`engine`, `local_rag`, `recorded`, confidence `70/100`): 
- **[palaseus/public-notices (1 stars, NOASSERTION)](https://github.com/palaseus/public-notices)** (`repository`, `github_repos`, `recorded`, confidence `85/100`): A public archive of administrative records, legal filings, correspondence, and notices, with SHA-256 document hashes and OpenTimestamps proofs for record preservation and integrity verification. Language: HTML. License: NOASSERTION.
