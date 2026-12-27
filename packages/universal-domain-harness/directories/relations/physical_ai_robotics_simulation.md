# 8-Lens Relation Dossier: Physical AI robotics simulation Genesis MuJoCo Menagerie LeRobot and PyLabRobot

- **Category:** Robotics & Physical AI
- **Generated (UTC):** `2026-12-27T03:07:48Z`
- **Lenses Covered:** `7 / 8`
- **Total Discovered Entries:** `33` (persisted `33` typed edges into Hybrid RAG + Graph)

## Similar & Homologs (`similar` -> edge `similar_to`)

_Direct equivalents, competing implementations, peer libraries, forks, and drop-in alternatives solving the same core problem._

- **[OpenRoboticsPhysicalAI Harness](file://packages/universal-domain-harness/exports/open-robotics-physical-ai/AGENTS.md)** (`harness`, `local_inventory`, `recorded`, confidence `85/100`): Physical AI, multi-physics robotics simulation, and wet-lab automation harness (Genesis, MuJoCo MJX/Menagerie, HuggingFace LeRobot, ROS 2, PyLabRobot) enforcing empirical actuator/mass bounds, conservation invariants, and deterministic sim-to-real verification.
- **[OpenSimulation Harness](file://packages/universal-domain-harness/exports/open-sim/AGENTS.md)** (`harness`, `local_inventory`, `recorded`, confidence `85/100`): Physics, digital-twin, and scientific simulation harness (MuJoCo, Rapier, Taichi, Mesa, WebGL2 CFD/FEA) enforcing empirical parameter sourcing, conservation invariants, finite stability, and deterministic replay.
- **[OpenNeuralGameDev & Weight-Space Shader Harness](file://packages/universal-domain-harness/exports/open-neural-gamedev-engine/AGENTS.md)** (`harness`, `local_inventory`, `recorded`, confidence `85/100`): Specialized harness for neural shaders (NVIDIA NTC, Slang cooperative vectors, SIREN/MLP pixel shaders), weight-space LoRA physical texture editing, small specialist game models (MicroShaderNet, WeightEditTextureNet, AdaptiveDirectorNet), and continuously adaptive AI game engines (deterministic ECS + fast-weight TTT/PACER adaptation).
- **[OpenHarnessForkScout Harness](file://packages/universal-domain-harness/exports/open-harness-fork-scout/AGENTS.md)** (`harness`, `local_inventory`, `recorded`, confidence `85/100`): Discovers, compares, and audits open-source agent harnesses, actively diverged GitHub forks, MCP server toolkits, and prompt-pack ecosystems, indexing parent-to-fork built_on and alternative_to edges into local Hybrid RAG + Graph.
- **[OpenClaude3DBuilder Harness](file://packages/universal-domain-harness/exports/open-claude-3d-builder/AGENTS.md)** (`harness`, `local_inventory`, `recorded`, confidence `85/100`): Retrieval-first AI 3D construction harness spanning Blender MCP, parametric Code-CAD (build123d, CadQuery, OpenSCAD), OpenBIM (IfcOpenShell/Bonsai), Gaussian Splatting (SuperSplat), and interactive Three.js/WebGPU browser viewers with headless mesh + visual verification.
- **[OpenAPIEndpointScout Harness](file://packages/universal-domain-harness/exports/open-api-endpoint-scout/AGENTS.md)** (`harness`, `local_inventory`, `recorded`, confidence `85/100`): Discovers, audits, and catalogs REST/GraphQL/WebSocket endpoints across APIs.guru OpenAPI specs, RapidAPI hubs, Public-APIs, gaming/media/AI/cloud APIs, recording exact auth schemes, free-tier quotas, per-unit pricing, and live schema verification.

## Concrete Systems & Runtimes (`systems` -> edge `implemented_by`)

_Runnable software systems, engines, protocols, harnesses, APIs, CLI tools, and production open-source codebases._

- **[DeepMind MuJoCo Menagerie Robot Models](https://github.com/google-deepmind/mujoco_menagerie)** (`engine`, `local_inventory`, `recorded`, confidence `85/100`): Public robotics sim index (catalog_only, html) covering robotics, physical-ai, simulation, xml.
- **[Genesis Multi-Physics Robotics Simulation Docs](https://genesis-world.readthedocs.io/en/latest/)** (`engine`, `local_inventory`, `recorded`, confidence `85/100`): Public robotics sim index (catalog_only, html) covering robotics, physical-ai, physics, simulation.
- **[HuggingFace LeRobot Open Robotics Hub](https://github.com/huggingface/lerobot)** (`engine`, `local_inventory`, `recorded`, confidence `85/100`): Public robotics sim index (catalog_only, html) covering robotics, physical-ai, datasets, ai.

## Ideas, Principles & Papers (`ideas` -> edge `conceptualizes`)

_Underlying algorithms, mental models, architectural principles, RFCs, design theories, and peer-reviewed research papers._

- **[The Shuttle Radar Topography Mission (2007, 10664 citations)](https://doi.org/10.1029/2005rg000183)** (`paper`, `openalex_papers`, `recorded`, confidence `85/100`): Scholarly work indexed in OpenAlex (2007), cited 10664 times. Primary venue/type: article.
- **[Data Feminism (2020, 2387 citations)](https://doi.org/10.21428/cb6ab371.95cefa5b)** (`paper`, `openalex_papers`, `recorded`, confidence `85/100`): Scholarly work indexed in OpenAlex (2020), cited 2387 times. Primary venue/type: book.
- **[Objaverse: A Universe of Annotated 3D Objects (2023, 2372 citations)](https://doi.org/10.1109/cvpr52729.2023.01263)** (`paper`, `openalex_papers`, `recorded`, confidence `85/100`): Scholarly work indexed in OpenAlex (2023), cited 2372 times. Primary venue/type: conference-paper.
- **[Blockchain technology in supply chain operations: Applications, challenges and research opportunities (2020, 2067 citations)](https://doi.org/10.1016/j.tre.2020.102067)** (`paper`, `openalex_papers`, `recorded`, confidence `85/100`): Scholarly work indexed in OpenAlex (2020), cited 2067 times. Primary venue/type: article.

## Measurements, Benchmarks & Rubrics (`measurements` -> edge `measured_by`)

_Quantitative metrics, evaluation harnesses, public datasets, SLAs, physical invariants, verification probes, and scoring rubrics._

- **[Numeric Kernel Probe](file://packages/universal-domain-harness/src/verifiers.py)** (`verifier`, `local_inventory`, `recorded`, confidence `85/100`): Headless Maker != Checker verification measurement probe 'numeric_kernel_probe' for automated benchmark evaluation (Physics, digital-twin, and scientific simulation harness (MuJoCo, Rapier, Taichi, Mesa, WebGL2 CFD/FEA) enforcing empirical parameter sourcing, conservation invariants, finite stability, and deterministic replay.).
- **[Web Visual Probe](file://packages/universal-domain-harness/src/verifiers.py)** (`verifier`, `local_inventory`, `recorded`, confidence `85/100`): Headless Maker != Checker verification measurement probe 'web_visual_probe' for automated benchmark evaluation (Retrieval-first Three.js and WebGL/WebGPU rendering harness pulling breaking changes, MIT iterated exemplars, and CC0 HDRI/PBR assets, verified via headless Chromium visual metrics.).
- **[Policy And Code Probe](file://packages/universal-domain-harness/src/verifiers.py)** (`verifier`, `local_inventory`, `recorded`, confidence `85/100`): Headless Maker != Checker verification measurement probe 'policy_and_code_probe' for automated benchmark evaluation (Retrieval-first business and engineering harness backed by public Intel and private Org Brains with zero-hardcoded AST, privacy, and plain-word verification.).
- **[State Graph Probe](file://packages/universal-domain-harness/src/verifiers.py)** (`verifier`, `local_inventory`, `recorded`, confidence `85/100`): Headless Maker != Checker verification measurement probe 'state_graph_probe' for automated benchmark evaluation (Multi-engine game design and prototyping harness (Godot, Babylon.js, PixiJS, Phaser, Bevy, Three.js) enforcing deterministic seeded reachability, game-feel telemetry, Web Audio synthesis, and zero runtime errors.).
- **[Mesh Asset Probe](file://packages/universal-domain-harness/src/verifiers.py)** (`verifier`, `local_inventory`, `recorded`, confidence `85/100`): Headless Maker != Checker verification measurement probe 'mesh_asset_probe' for automated benchmark evaluation (3D modeling, PBR material, and engine-export harness (Blender, glTF/GLB, CAD) enforcing real-world scale, triangle budgets, normals, UVs, PBR textures, and collision proxy checks.).
- **[Media Stream Probe](file://packages/universal-domain-harness/src/verifiers.py)** (`verifier`, `local_inventory`, `recorded`, confidence `85/100`): Headless Maker != Checker verification measurement probe 'media_stream_probe' for automated benchmark evaluation (Motion graphics, programmatic video, and animation harness (Remotion, FFmpeg, GSAP, Canvas2D, procedural shaders) verifying frame-0 hook, active motion delta, audio headroom, and stream integrity.).

## Adjacent Workflows & Neighbors (`adjacent` -> edge `adjacent_to`)

_Immediate upstream inputs, downstream consumers, sibling subsystems, and integration surfaces one hop away._

- **[Stream 03 Release And Breaking Changes](file://packages/universal-intel-spiders/config/spider_targets_grid.json)** (`spider`, `local_inventory`, `recorded`, confidence `85/100`): Monitors official GitHub Releases, PyPI, and npm registries across 3D engines, simulation kernels, databases, web runtimes, and AI tools.
- **[OpenAlex Scholarly Works API](https://api.openalex.org/works)** (`engine`, `local_inventory`, `recorded`, confidence `85/100`): Public academic science index (openalex, json) covering simulation, science, medical, engineering, ai, economics.
- **[arXiv Query API](https://export.arxiv.org/api/query)** (`engine`, `local_inventory`, `recorded`, confidence `85/100`): Public academic science index (arxiv_atom, xml) covering simulation, graphics, ai, science.

## Tangential & Cross-Domain Bridges (`tangential` -> edge `tangential_to`)

_Structurally isomorphic mechanisms from unrelated industries and sciences that solve an analogous mathematical or operational problem._

- **[Process Control & Digital Twins -> Physical AI Sim-to-Real, Battery Dispatch & Precision Ag](https://en.wikipedia.org/wiki/Digital_twin)** (`bridge`, `cross_domain_bridges`, `modeled`, confidence `85/100`): Chemical Process Control & Power Systems Engineering -> Multi-Physics Robotics Training (Genesis/MuJoCo), Utility LFP Storage Arbitrage, and Precision Agriculture: Coupling high-speed physics/energy state-space simulators with empirical sensor feedback loops lets controllers test extreme failure regimes in milliseconds before actuating physical robots, inverters, or irrigation valves. Measurement: Sim-to-real transfer gap (%), round-trip energy efficiency (%), LCOE ($/MWh), and safety-constraint violation count.
- **[Closed-Loop Control Theory (PID / MPC) -> Self-Tuning Harnesses & Spider Fleets](https://en.wikipedia.org/wiki/Model_predictive_control)** (`bridge`, `cross_domain_bridges`, `modeled`, confidence `85/100`): Aerospace & Industrial Process Control Engineering -> Adaptive Agent Harnesses, Rate-Limited Crawlers, and Hybrid RAG Weight Tuning: Treating submission throughput, retrieval weights, and retry budgets as bounded state variables with anti-windup clamping (ParameterBounds) prevents oscillation and runaway amplification just like flight controllers and chemical plant regulators. Measurement: Settling time, overshoot percent, steady-state error, and stability margin under burst load.
- **[Double-Entry Accounting & Conservation Laws -> Deterministic Verification Receipts](https://en.wikipedia.org/wiki/Symplectic_integrator)** (`bridge`, `cross_domain_bridges`, `modeled`, confidence `85/100`): Renaissance Double-Entry Bookkeeping & Hamiltonian Mechanics -> Reproducible Software Benchmarks, Symplectic Solvers, and Content Provenance Ledgers: Every state transition must conserve an invariant (debits equal credits; total Hamiltonian energy drift bounded; input SHA-256 matches output artifact SHA-256) so silent corruption becomes mathematically detectable. Measurement: Max invariant drift, SHA-256 replay determinism rate (%), and ledger balance residual.
- **[Universal Intelligence: A Definition of Machine Intelligence (2007, 1567 citations)](https://doi.org/10.1007/s11023-007-9079-x)** (`paper`, `openalex_papers`, `recorded`, confidence `85/100`): Scholarly work indexed in OpenAlex (2007), cited 1567 times. Primary venue/type: article.
- **[The Next Decade in AI: Four Steps Towards Robust Artificial Intelligence (2020, 1047 citations)](https://doi.org/10.48550/arxiv.2002.06177)** (`paper`, `openalex_papers`, `recorded`, confidence `85/100`): Scholarly work indexed in OpenAlex (2020), cited 1047 times. Primary venue/type: preprint.
- **[Magnetic Soft Materials and Robots (2022, 1023 citations)](https://doi.org/10.1021/acs.chemrev.1c00481)** (`paper`, `openalex_papers`, `recorded`, confidence `85/100`): Scholarly work indexed in OpenAlex (2022), cited 1023 times. Primary venue/type: review.

## Opposites, Inversions & Contrarians (`opposite` -> edge `opposite_of`)

_Direct architectural inversions, competing philosophies, trade-off opposites, counter-patterns, and adversarial stress tests._

- **[Fine-Grained Time-Stepped Numerical Simulation (FEA / CFD / Particle Solvers) vs. Closed-Form Analytical Bounds, Dimensional Analysis, and Reduced-Order Surrogate Models](https://en.wikipedia.org/wiki/Dimensional_analysis)** (`inversion`, `inversion_pairs`, `modeled`, confidence `85/100`): Opposite: Closed-Form Analytical Bounds, Dimensional Analysis, and Reduced-Order Surrogate Models. Why: Running dense numerical solvers without analytical sanity bounds hides discretization instabilities and wastes orders of magnitude of compute; closed-form approximations give instant bounds and unit-check references. Wins when: Early parameter sweeps, real-time interactive previews, safety-margin sanity checks, and embedded edge hardware. Compare via: Relative error against exact analytical benchmark, compute FLOPs per sweep, and CFL numerical stability margin.
- **[Client-Side Real-Time WebGL/WebGPU Rasterization vs. Server-Side Offline Path Tracing / Cloud Pixel Streaming (or 2D Vector/SVG Projection)](https://en.wikipedia.org/wiki/Path_tracing)** (`inversion`, `inversion_pairs`, `modeled`, confidence `70/100`): Opposite: Server-Side Offline Path Tracing / Cloud Pixel Streaming (or 2D Vector/SVG Projection). Why: Client-side WebGL scales cheaply per viewer and works offline, whereas server-side path tracing wins photorealism on weak GPUs and pure 2D SVG/Canvas wins clarity, accessibility, and battery life when 3D depth adds no information. Wins when: Photorealistic CAD visualization on thin mobile clients, or data-dense dashboards where 3D perspective distorts value comparison. Compare via: First-frame latency (ms), GPU wattage, polygon budget vs WebRTC bitrate (Mbps) and server cost per concurrent viewer.
- **[Constructing Regional Advantage: Platform Policies Based on Related Variety and Differentiated Knowledge Bases (2011, 1449 citations)](https://doi.org/10.1080/00343404.2010.543126)** (`paper`, `openalex_papers`, `recorded`, confidence `85/100`): Scholarly work indexed in OpenAlex (2011), cited 1449 times. Primary venue/type: article.
- **[Toward an Entrepreneurial Ecosystem Research Program (2021, 1225 citations)](https://doi.org/10.1177/1042258721998948)** (`paper`, `openalex_papers`, `recorded`, confidence `85/100`): Scholarly work indexed in OpenAlex (2021), cited 1225 times. Primary venue/type: article.
- **[Research On Degrowth (2018, 1080 citations)](https://doi.org/10.1146/annurev-environ-102017-025941)** (`paper`, `openalex_papers`, `recorded`, confidence `85/100`): Scholarly work indexed in OpenAlex (2018), cited 1080 times. Primary venue/type: review.

## Complementary Force Multipliers (`complementary` -> edge `complements`)

_Pairings, verification layers, monitoring substrates, and lineage upgrades that multiply reliability or output quality._

- No entries recorded for this lens yet.
