#!/usr/bin/env python3
"""Universal Domain Harness JSON-RPC 2.0 stdio MCP server.

Exposes retrieval-first preflight, brief building, headless domain verification,
full 6-stage harness execution, and drop-in generation to any MCP-compatible host.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

PKG_ROOT = Path(__file__).resolve().parent.parent
if str(PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(PKG_ROOT))

from src.advanced_systems_probes import (
    run_infra_ledger_and_urdf_probe,
    run_investigation_persistence_probe,
    run_ir_stats_and_differential_probe,
)
from src.persistent_investigator import InvestigationStateStore, evaluate_case_transition
from src.domain_verification_probes import (
    run_accessibility_and_action_probe,
    run_commercial_arithmetic_probe,
    run_eligibility_and_localization_probe,
    run_formal_and_dimensional_probe,
    run_migration_and_restore_probe,
    run_skeletal_and_dfm_asset_probe,
)
from src.dropin_generator import emit_profile_dropins
from src.fork_scout import scout_harnesses_and_forks
from src.frontier_systems_probes import (
    run_geospatial_and_table_probe,
    run_query_plan_and_crypto_probe,
    run_realtime_eval_and_protocol_probe,
    run_supply_chain_and_ci_probe,
)
from src.governance_and_db_stack import (
    provision_and_benchmark_db_stack,
    run_rule_enforcement_audit,
    validate_governance_hierarchy,
)
from src.grid_kernel import NodeGrid, ProfileRegistry
from src.harness_engine import UniversalHarnessEngine
from src.hybrid_rag_graph import HybridRagGraphStore
from src.jagged_frontier_engine import push_jagged_frontier_cycle
from src.media_to_spatial_engine import (
    analyze_stream_and_plan_clips,
    reconstruct_video_to_mesh_and_scene,
)
from src.meta_learning_factory import (
    extract_meta_learnings,
    forge_intel_and_text_artifacts,
    synthesize_validated_skills,
)
from src.benchmark_runner_engine import (
    execute_multi_industry_benchmark_suite,
    run_benchmark_execution_scorecard_probe,
)
from src.relation_atlas import RelationLensRegistry, build_directory_atlas, explore_topic_relations
from src.spatiotemporal_5w1h_engine import (
    build_multi_industry_5w1h_benchmark_suite,
    detect_spatiotemporal_conflicts,
    generate_5w1h_question_lattice,
    query_world_state_at,
    run_spatiotemporal_5w1h_probe,
)
from src.variation_compiler import VariationAxisRegistry, compile_variation
from src.verbatim_transcript_engine import (
    detect_cross_examination_contradictions,
    parse_verbatim_transcript_text,
    run_verbatim_transcript_and_causal_probe,
    verify_causal_dag,
)


TOOLS_MANIFEST: list[dict[str, Any]] = [
    {
        "name": "harness_list_profiles",
        "description": "List all declarative specialized harness profiles, aliases, and verification probes.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "harness_preflight",
        "description": "Query intel.teleionlabs.com (and optional private Org Brain) for breaking changes, exemplars, and assets before building.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "profile": {"type": "string"},
                "task": {"type": "string"},
                "private_org_brain_url": {"type": "string"},
                "private_org_brain_key": {"type": "string"},
            },
            "required": ["task"],
        },
    },
    {
        "name": "harness_build_brief",
        "description": "Produce a structured synthesis brief combining Intel preflight hits with domain rules and verification gates.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "profile": {"type": "string"},
                "task": {"type": "string"},
            },
            "required": ["task"],
        },
    },
    {
        "name": "harness_verify",
        "description": "Run headless domain verification probes (web visual, state graph, 3D mesh, video/audio media, numeric sim, or code/policy) on a local target.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "profile": {"type": "string"},
                "target_path": {"type": "string"},
                "output_dir": {"type": "string"},
            },
            "required": ["target_path"],
        },
    },
    {
        "name": "harness_run_cycle",
        "description": "Run the full 6-stage retrieval-first, headless-verified harness loop and emit a confidence-scored receipt.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "profile": {"type": "string"},
                "task": {"type": "string"},
                "target_path": {"type": "string"},
                "output_dir": {"type": "string"},
                "skip_preflight": {"type": "boolean"},
            },
            "required": ["task", "target_path"],
        },
    },
    {
        "name": "harness_emit_dropin",
        "description": "Generate ready-to-use AGENTS.md, CLAUDE.md, cursor_rule.mdc, SKILL.md, and mcp_config.json bundles for all profiles.",
        "inputSchema": {
            "type": "object",
            "properties": {"exports_root": {"type": "string"}},
        },
    },
    {
        "name": "harness_list_axes",
        "description": "List all declared language runtimes (Python, TypeScript, C++17, Rust, Rattle/R, GDScript, Go, GLSL/WGSL, Bash), visual/output styles, and prompt pack modes.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "harness_compile_variation",
        "description": "Compile a specific (profile, language, style, prompt_pack) variation into PROMPT_PACK.md, starter code, and JSON manifest.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "profile": {"type": "string"},
                "language": {"type": "string"},
                "style": {"type": "string"},
                "prompt_pack": {"type": "string"},
                "output_dir": {"type": "string"},
            },
            "required": ["profile", "language", "style", "prompt_pack"],
        },
    },
    {
        "name": "harness_rag_ingest",
        "description": "Ingest scoped nodes and typed edges (newer_than, disagrees_with, belongs_to, related_to) into the local self-improving Hybrid RAG + Graph store.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "scope_id": {"type": "string"},
                "nodes": {"type": "array"},
                "edges": {"type": "array"},
            },
            "required": ["scope_id", "nodes"],
        },
    },
    {
        "name": "harness_rag_query",
        "description": "Query the scoped local Hybrid RAG + Graph store (FTS5 + cosine vectors + multi-hop graph traversal + conflict/supersession awareness).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "scope_id": {"type": "string"},
                "query": {"type": "string"},
                "top_k": {"type": "integer"},
            },
            "required": ["scope_id", "query"],
        },
    },
    {
        "name": "harness_rag_hydrate",
        "description": "Run live Intel preflight for a profile and task, ingest all retrieved hits and graph edges into the local Hybrid RAG + Graph store, and return top hybrid matches.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "profile": {"type": "string"},
                "scope_id": {"type": "string"},
                "task": {"type": "string"},
            },
            "required": ["scope_id", "task"],
        },
    },
    {
        "name": "harness_scout_forks",
        "description": "Search open-source coding harnesses, agent frameworks, and active GitHub forks, indexing parent-to-fork built_on edges into the local Hybrid RAG + Graph store.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "scope_id": {"type": "string"},
            },
            "required": ["query"],
        },
    },
    {
        "name": "harness_explore_relations",
        "description": "Explore any topic across 8 relational lenses (similar, systems, ideas, measurements, adjacent, tangential, opposite, complementary), persisting typed edges in SQLite and writing Markdown + JSON dossiers.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "topic": {"type": "string"},
                "scope_id": {"type": "string"},
                "category": {"type": "string"},
                "live_web": {"type": "boolean"},
                "live_intel": {"type": "boolean"},
            },
            "required": ["topic"],
        },
    },
    {
        "name": "harness_build_directories",
        "description": "Rebuild the complete browsable Markdown, JSON, and interactive HTML Directory Atlas (systems, ideas, measurements, tangential, opposites, catalogs, and 8-lens dossiers).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "directories_root": {"type": "string"},
                "explore_default_seeds": {"type": "boolean"},
                "live_web": {"type": "boolean"},
                "live_intel": {"type": "boolean"},
            },
        },
    },
    {
        "name": "harness_setup_db_stack",
        "description": "Provision and benchmark a 4-tier database stack (SQLite WAL RAG+Graph, Governance SQLite, DuckDB+Parquet warehouse, Postgres+pgvector RLS DDL) with isolation, supersession, and latency verification.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "stack_dir": {"type": "string"},
                "scope_prefix": {"type": "string"},
            },
        },
    },
    {
        "name": "harness_validate_hierarchy",
        "description": "Audit a multi-tier agent/organizational hierarchy DAG for acyclicity, strict tier ordering, permission ceilings, escalation paths, and Maker != Checker separation of duties.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "hierarchy_path": {"type": "string"},
                "out_path": {"type": "string"},
            },
        },
    },
    {
        "name": "harness_enforce_rules",
        "description": "Mechanically enforce AST zero-magic-literals, domain-agnostic naming, PII/secret scanning, em-dash bans, and declarative grid validity across target repositories, emitting a SHA-256 signed receipt.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_paths": {"type": "array"},
                "out_path": {"type": "string"},
            },
        },
    },
    {
        "name": "harness_extract_meta_learnings",
        "description": "Mine local spider fleet, durable queue, Hybrid RAG + Graph, and continuous improver SQLite ledgers to extract empirical recorded meta-learnings and persist bi-temporal lineage into meta_learning_memory.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "out_dir": {"type": "string"},
                "persist_to_rag": {"type": "boolean"},
            },
        },
    },
    {
        "name": "harness_synthesize_skills",
        "description": "Distill mined meta-learnings and empirical failure anti-patterns into lint-verified SKILL.md packages with append-only evolution logs.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "out_dir": {"type": "string"},
            },
        },
    },
    {
        "name": "harness_forge_intel_and_text",
        "description": "Synthesize primary-source-grounded field guides, ready-to-check Intel bit drafts from demand seeds, and durable-queue graduation proposals.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "out_dir": {"type": "string"},
            },
        },
    },
    {
        "name": "harness_push_jagged_frontier",
        "description": "Pull live intel.teleionlabs.com routines, 7-dimension rubric rules, /wanted.json zero-bit gaps, and /todo.json items to score the 8-axis Jagged Frontier, persist typed graph connections, and synthesize a contamination-free benchmark suite and playbook.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "out_dir": {"type": "string"},
                "live_intel": {"type": "boolean"},
            },
        },
    },
    {
        "name": "harness_clip_stream_highlights",
        "description": "Analyze a stream recording or long-form video with FFmpeg + NumPy to detect motion/edge/contrast highlight peaks, compile a draft-only rights preflight, and render 9:16 vertical highlight clips.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "video_path": {"type": "string"},
                "out_dir": {"type": "string"},
                "render_sample_clip": {"type": "boolean"},
            },
            "required": ["video_path"],
        },
    },
    {
        "name": "harness_reconstruct_video_to_3d",
        "description": "Extract keyframes, palette, lighting direction, camera drift, and multi-frame depth relief from a source video to compile a valid glTF 2.0 3D mesh, zero-CDN interactive WebGL2 recreation HTML, and drop-in Three.js ES module.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "video_path": {"type": "string"},
                "out_dir": {"type": "string"},
            },
            "required": ["video_path"],
        },
    },
    {
        "name": "harness_audit_commercial_schedule",
        "description": "Verify pricebook markup-vs-margin math, Good/Better/Best tier monotonicity, SaaS multi-seat TCO and 30-day freshness, or SaaS LTV/CAC unit economics.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_path": {"type": "string"},
                "out_dir": {"type": "string"},
            },
            "required": ["target_path"],
        },
    },
    {
        "name": "harness_audit_skeletal_or_dfm_asset",
        "description": "Audit a rigged glTF character (acyclic bones, inverseBindMatrices, normalized skin weights == 1.0) or watertight manifold STL / hardware DFM manifest.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_path": {"type": "string"},
                "out_dir": {"type": "string"},
            },
            "required": ["target_path"],
        },
    },
    {
        "name": "harness_audit_a11y_or_browser_action",
        "description": "Verify HTML WCAG 2.2 luminance contrast (>= 4.5:1) and semantic landmarks, or audit a browser/computer-use action receipt for DOM prompt-injection quarantine and postconditions.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_path": {"type": "string"},
                "out_dir": {"type": "string"},
            },
            "required": ["target_path"],
        },
    },
    {
        "name": "harness_run_migration_or_restore_drill",
        "description": "Run a live isolated SQLite forward/idempotent/rollback schema migration roundtrip OR a non-destructive sandbox backup-restore and chaos RTO drill.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_path": {"type": "string"},
                "out_dir": {"type": "string"},
            },
            "required": ["target_path"],
        },
    },
    {
        "name": "harness_audit_formal_or_protocol_spec",
        "description": "Verify formal proof files (sorry-free + optional Z3), scientific molar dilution conservation, OpenAPI/MCP breaking-change diffs, or SRE SLO error-budget burn math.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_path": {"type": "string"},
                "out_dir": {"type": "string"},
            },
            "required": ["target_path"],
        },
    },
    {
        "name": "harness_audit_eligibility_or_localization",
        "description": "Audit grants, cloud credits, fellowships, or insurance deadlines/criteria OR multilingual localization key/placeholder/numeric/expansion parity.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_path": {"type": "string"},
                "out_dir": {"type": "string"},
            },
            "required": ["target_path"],
        },
    },
    {
        "name": "harness_audit_supply_chain_or_ci",
        "description": "Audit SBOM exact version pinning/SPDX licenses/CVEs, GitHub Actions CI SHA-pinning/least-privilege permissions, or edge Worker/WASM bundle and cold-start budgets.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_path": {"type": "string"},
                "out_dir": {"type": "string"},
            },
            "required": ["target_path"],
        },
    },
    {
        "name": "harness_audit_sql_plan_or_crypto",
        "description": "Run LIVE isolated SQLite EXPLAIN QUERY PLAN index-coverage checks OR static cryptography/JWT/TLS/CORS antipattern audits.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_path": {"type": "string"},
                "out_dir": {"type": "string"},
            },
            "required": ["target_path"],
        },
    },
    {
        "name": "harness_audit_geospatial_or_table",
        "description": "Verify GeoJSON WGS84 coordinate bounds, closed polygon rings, and Haversine route distances OR invoice/receipt line-item and tax arithmetic reconciliation.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_path": {"type": "string"},
                "out_dir": {"type": "string"},
            },
            "required": ["target_path"],
        },
    },
    {
        "name": "harness_audit_eval_voice_or_protocol",
        "description": "Verify prompt/eval non-regression and cost scorecards, real-time voice sub-800ms turn latency and consent, or multi-agent MCP/A2A loop and budget guards.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_path": {"type": "string"},
                "out_dir": {"type": "string"},
            },
            "required": ["target_path"],
        },
    },
    {
        "name": "harness_audit_iac_ledger_or_urdf",
        "description": "Audit Kubernetes/IaC hardening YAML, double-entry accounting ledgers (debits==credits), privacy/DSAR data maps, URDF robot XML kinematics/inertia, or factual vendor contract checklists.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_path": {"type": "string"},
                "out_dir": {"type": "string"},
            },
            "required": ["target_path"],
        },
    },
    {
        "name": "harness_audit_ir_ab_or_kernel",
        "description": "Compute exact Search/RAG NDCG@k, MRR@k, Recall@k, A/B SRM chi-square randomization health, differential/CRDT equivalence, or GPU kernel roofline feasibility.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_path": {"type": "string"},
                "out_dir": {"type": "string"},
            },
            "required": ["target_path"],
        },
    },
    {
        "name": "harness_case_init_and_add_lead",
        "description": "Create or resume a crash-safe SQLite WAL persistent investigation case, seed competing + null hypotheses (ACH), and enqueue spawnable multi-hop leads.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "db_path": {"type": "string"},
                "case_id": {"type": "string"},
                "scope_id": {"type": "string"},
                "title": {"type": "string"},
                "question": {"type": "string"},
                "hypotheses": {"type": "array"},
                "leads": {"type": "array"},
            },
            "required": ["case_id", "title", "question"],
        },
    },
    {
        "name": "harness_case_record_evidence_and_contradiction",
        "description": "Persist SHA-256 content-addressed exhibits, record hypothesis falsification attempts, log contradictions (auto-spawning reconciliation leads), or register dead ends.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "db_path": {"type": "string"},
                "case_id": {"type": "string"},
                "evidence_items": {"type": "array"},
                "contradictions": {"type": "array"},
                "dead_ends": {"type": "array"},
            },
            "required": ["case_id"],
        },
    },
    {
        "name": "harness_case_compile_wakeup_packet",
        "description": "Compile a stateless fresh-context CASE_WAKEUP_PACKET.md from SQLite (top open frontier leads, ACH matrix, open contradictions, dead ends, and stall-recovery escalation rung).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "db_path": {"type": "string"},
                "case_id": {"type": "string"},
                "out_dir": {"type": "string"},
                "stall_reason": {"type": "string"},
            },
            "required": ["case_id"],
        },
    },
    {
        "name": "harness_case_poll_watchlists",
        "description": "Poll parked status=watching leads (local files or HTTPS URLs), detect SHA-256 diffs, append superseded_by evidence, and automatically reopen cases on new evidence.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "db_path": {"type": "string"},
                "case_id": {"type": "string"},
                "force_due": {"type": "boolean"},
            },
            "required": ["case_id"],
        },
    },
    {
        "name": "harness_audit_investigation_persistence",
        "description": "Run Probe #29 anti-premature-closure gate (min hops, independent origins, null+rival falsification, drained frontier, reconciled contradictions, 4-axis confidence) and emit transition decision.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_path": {"type": "string"},
                "db_path": {"type": "string"},
                "case_id": {"type": "string"},
                "out_dir": {"type": "string"},
            },
        },
    },
    {
        "name": "harness_5w1h_world_state_and_audit",
        "description": "Reconstruct exact Who/What/Where/When/Why/How world state at any UTC moment, detect bilocation & Haversine impossible-travel conflicts, build the 6-axis 5W1H question lattice, and run Probe #30.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_path": {"type": "string"},
                "target_time_utc": {"type": "string"},
                "out_dir": {"type": "string"},
            },
            "required": ["target_path"],
        },
    },
    {
        "name": "harness_build_multi_industry_5w1h_benchmark",
        "description": "Compile a 96-task, 24-industry, zero-contamination 5W1H, verbatim transcript & causal investigation benchmark suite with matched benign twins.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "out_dir": {"type": "string"},
            },
        },
    },
    {
        "name": "harness_parse_transcript_and_causal_audit",
        "description": "Parse raw verbatim transcript text into SHA-256 line-numbered turns, detect cross-examination impeachments, verify causal DAG acyclicity & temporal arrow, or run Probe #31.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_path": {"type": "string"},
                "raw_text": {"type": "string"},
                "exhibit_id": {"type": "string"},
                "source_url": {"type": "string"},
                "out_dir": {"type": "string"},
            },
        },
    },
    {
        "name": "harness_run_24industry_benchmark_scorecard",
        "description": "Compile and live-execute all 96 tasks across 24 industries against registered headless probes, outputting Sensitivity, Specificity, Brier Score, ECE Calibration, and Abstention Precision.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "out_dir": {"type": "string"},
            },
        },
    },
    {
        "name": "harness_audit_benchmark_scorecard",
        "description": "Run Probe #32 to independently recompute TPR, TNR, Brier Score, and ECE from raw task_results and block inflated or poorly calibrated benchmark scorecards.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_path": {"type": "string"},
                "out_dir": {"type": "string"},
            },
            "required": ["target_path"],
        },
    },
]


class HarnessMcpServer:
    """Pure-stdlib newline-delimited JSON-RPC 2.0 stdio MCP server."""

    def __init__(self) -> None:
        self.grid = NodeGrid.from_file(PKG_ROOT / "config" / "harness_kernel_grid.json")
        self.registry = ProfileRegistry.from_file(PKG_ROOT / "config" / "harness_profiles_grid.json")
        self.axes = VariationAxisRegistry.from_file(PKG_ROOT / "config" / "variation_axes_grid.json")
        self.lenses = RelationLensRegistry.from_file(PKG_ROOT / "config" / "relation_lenses_grid.json")
        self.gov_cfg = json.loads((PKG_ROOT / "config" / "governance_hierarchy_grid.json").read_text(encoding="utf-8"))
        self.meta_cfg = json.loads((PKG_ROOT / "config" / "meta_learning_grid.json").read_text(encoding="utf-8"))
        self.rubric_cfg = json.loads((PKG_ROOT / "config" / "jagged_frontier_rubrics_grid.json").read_text(encoding="utf-8"))
        self.spatial_cfg = json.loads((PKG_ROOT / "config" / "media_to_spatial_grid.json").read_text(encoding="utf-8"))
        self.inv_persist_cfg = json.loads((PKG_ROOT / "config" / "investigation_persistence_grid.json").read_text(encoding="utf-8"))
        self.real_case_corpus_cfg = json.loads((PKG_ROOT / "config" / "real_case_corpus_grid.json").read_text(encoding="utf-8"))
        self.engine = UniversalHarnessEngine(self.grid, self.registry)
        self.default_profile = os.environ.get("UNIVERSAL_HARNESS_DEFAULT_PROFILE", "teleion-harness")

    def handle_message(self, msg: dict[str, Any]) -> dict[str, Any] | None:
        method = str(msg.get("method") or "")
        req_id = msg.get("id")
        params = dict(msg.get("params") or {})

        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "universal-domain-harness", "version": "1.0.0"},
                },
            }
        if method.startswith("notifications/"):
            return None
        if method == "ping":
            return {"jsonrpc": "2.0", "id": req_id, "result": {}}
        if method == "tools/list":
            return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS_MANIFEST}}
        if method == "tools/call":
            name = str(params.get("name") or "")
            args = dict(params.get("arguments") or {})
            try:
                out = self._dispatch_tool(name, args)
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": json.dumps(out, indent=1)}],
                        "isError": False,
                    },
                }
            except Exception as exc:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": json.dumps({"ok": False, "error": str(exc)})}],
                        "isError": True,
                    },
                }
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -1, "message": f"Unsupported method: {method}"},
        }

    def _dispatch_tool(self, name: str, args: dict[str, Any]) -> dict[str, Any]:
        profile = str(args.get("profile") or self.default_profile)
        if name == "harness_list_profiles":
            return {"profiles": self.registry.list_summaries()}
        if name == "harness_preflight":
            return self.engine.run_preflight(
                profile,
                str(args.get("task") or ""),
                private_org_brain_url=str(args.get("private_org_brain_url") or ""),
                private_org_brain_key=str(args.get("private_org_brain_key") or ""),
            )
        if name == "harness_build_brief":
            return self.engine.build_synthesis_brief(profile, str(args.get("task") or ""))
        if name == "harness_verify":
            out_dir = Path(str(args.get("output_dir") or (PKG_ROOT / "runs" / "mcp_verify")))
            return self.engine.run_verification(profile, Path(str(args["target_path"])), out_dir)
        if name == "harness_run_cycle":
            out_dir = Path(str(args.get("output_dir") or (PKG_ROOT / "runs" / "mcp_cycle")))
            return self.engine.run_full_cycle(
                profile,
                str(args.get("task") or ""),
                Path(str(args["target_path"])),
                out_dir,
                skip_preflight=bool(args.get("skip_preflight", False)),
            )
        if name == "harness_emit_dropin":
            root = Path(str(args.get("exports_root") or (PKG_ROOT / "exports")))
            return emit_profile_dropins(PKG_ROOT, self.grid, self.registry, root)
        if name == "harness_list_axes":
            out = self.axes.list_axes()
            out["total_profiles"] = len(self.registry.profiles)
            out["total_combinations"] = self.axes.combination_count(len(self.registry.profiles))
            return out
        if name == "harness_compile_variation":
            out_dir = Path(str(args["output_dir"])) if args.get("output_dir") else None
            return compile_variation(
                str(args["profile"]),
                str(args["language"]),
                str(args["style"]),
                str(args["prompt_pack"]),
                self.registry,
                self.axes,
                self.grid,
                out_dir=out_dir,
            )
        if name == "harness_rag_ingest":
            store = HybridRagGraphStore(PKG_ROOT / "state" / "hybrid_rag_graph.sqlite", self.grid)
            try:
                scope = str(args["scope_id"])
                for n in list(args.get("nodes") or []):
                    store.upsert_node(
                        scope,
                        str(n["node_id"]),
                        str(n.get("node_kind", "fact")),
                        str(n.get("title", "")),
                        str(n.get("short_text", "")),
                        str(n.get("body_text", "")),
                        source_url=str(n.get("source_url", "")),
                        confidence=n.get("confidence"),
                        provenance_tag=str(n.get("provenance_tag", "recorded")),
                        attributes=dict(n.get("attributes") or {}),
                    )
                for e in list(args.get("edges") or []):
                    store.add_edge(
                        scope,
                        str(e["from_node"]),
                        str(e["to_node"]),
                        str(e.get("edge_kind", "related_to")),
                        strength=e.get("strength"),
                        why=str(e.get("why", "")),
                    )
                return {"ok": True, "stats": store.stats()}
            finally:
                store.close()
        if name == "harness_rag_query":
            store = HybridRagGraphStore(PKG_ROOT / "state" / "hybrid_rag_graph.sqlite", self.grid)
            try:
                return store.query_hybrid(
                    str(args["scope_id"]),
                    str(args["query"]),
                    top_k=args.get("top_k"),
                )
            finally:
                store.close()
        if name == "harness_rag_hydrate":
            pf = self.engine.run_preflight(profile, str(args["task"]))
            store = HybridRagGraphStore(PKG_ROOT / "state" / "hybrid_rag_graph.sqlite", self.grid)
            try:
                hyd = store.hydrate_from_preflight(str(args["scope_id"]), pf["preflight"])
                q_res = store.query_hybrid(str(args["scope_id"]), str(args["task"]))
                return {"ok": True, "hydrated": hyd, "top_results": q_res["results"]}
            finally:
                store.close()
        if name == "harness_scout_forks":
            scope = str(args.get("scope_id") or "harness_forks")
            return scout_harnesses_and_forks(
                str(args["query"]),
                self.grid,
                out_path=PKG_ROOT / "runs" / "mcp_forks" / "fork_scout_report.json",
                rag_db_path=PKG_ROOT / "state" / "hybrid_rag_graph.sqlite",
                scope_id=scope,
            )
        if name == "harness_explore_relations":
            return explore_topic_relations(
                str(args["topic"]),
                PKG_ROOT,
                self.grid,
                self.registry,
                self.lenses,
                PKG_ROOT / "state" / "hybrid_rag_graph.sqlite",
                scope_id=str(args.get("scope_id") or "relation_atlas"),
                live_web=bool(args.get("live_web", False)),
                live_intel=bool(args.get("live_intel", False)),
                out_dir=PKG_ROOT / "directories" / "relations",
                category=str(args.get("category") or "General"),
            )
        if name == "harness_build_directories":
            d_root = Path(str(args["directories_root"])) if args.get("directories_root") else (PKG_ROOT / "directories")
            return build_directory_atlas(
                PKG_ROOT,
                self.grid,
                self.registry,
                self.lenses,
                PKG_ROOT / "state" / "hybrid_rag_graph.sqlite",
                directories_root=d_root,
                explore_default_seeds=bool(args.get("explore_default_seeds", False)),
                live_web=bool(args.get("live_web", False)),
                live_intel=bool(args.get("live_intel", False)),
            )
        if name == "harness_setup_db_stack":
            s_dir = Path(str(args.get("stack_dir") or (PKG_ROOT / "runs" / "mcp_db_stack")))
            return provision_and_benchmark_db_stack(s_dir, self.gov_cfg, self.grid, scope_prefix=str(args.get("scope_prefix") or "mcp_tenant"))
        if name == "harness_validate_hierarchy":
            h_doc = json.loads(Path(str(args["hierarchy_path"])).read_text(encoding="utf-8")) if args.get("hierarchy_path") else dict(self.gov_cfg.get("default_hierarchy") or {})
            out_p = Path(str(args["out_path"])) if args.get("out_path") else (PKG_ROOT / "runs" / "mcp_governance" / "hierarchy_audit.json")
            return validate_governance_hierarchy(h_doc, self.grid, out_path=out_p)
        if name == "harness_enforce_rules":
            t_paths = [Path(str(x)) for x in list(args.get("target_paths") or [str(PKG_ROOT)])]
            out_p = Path(str(args["out_path"])) if args.get("out_path") else (PKG_ROOT / "runs" / "mcp_governance" / "rule_enforcement_receipt.json")
            return run_rule_enforcement_audit(t_paths, self.gov_cfg, self.grid, out_path=out_p)
        if name == "harness_extract_meta_learnings":
            o_dir = Path(str(args["out_dir"])) if args.get("out_dir") else None
            return extract_meta_learnings(
                PKG_ROOT,
                self.grid,
                self.meta_cfg,
                out_dir=o_dir,
                persist_to_rag=bool(args.get("persist_to_rag", True)),
            )
        if name == "harness_synthesize_skills":
            o_dir = Path(str(args["out_dir"])) if args.get("out_dir") else None
            return synthesize_validated_skills(PKG_ROOT, self.grid, self.meta_cfg, out_dir=o_dir)
        if name == "harness_forge_intel_and_text":
            o_dir = Path(str(args["out_dir"])) if args.get("out_dir") else None
            return forge_intel_and_text_artifacts(PKG_ROOT, self.grid, self.meta_cfg, out_dir=o_dir)
        if name == "harness_push_jagged_frontier":
            o_dir = Path(str(args["out_dir"])) if args.get("out_dir") else None
            return push_jagged_frontier_cycle(PKG_ROOT, self.grid, self.rubric_cfg, out_dir=o_dir, live_intel=bool(args.get("live_intel", True)))
        if name == "harness_clip_stream_highlights":
            o_dir = Path(str(args.get("out_dir") or (PKG_ROOT / "runs" / "mcp_stream_clips")))
            return analyze_stream_and_plan_clips(
                Path(str(args["video_path"])),
                self.grid,
                self.spatial_cfg,
                o_dir,
                render_sample_clip=bool(args.get("render_sample_clip", True)),
            )
        if name == "harness_reconstruct_video_to_3d":
            o_dir = Path(str(args.get("out_dir") or (PKG_ROOT / "runs" / "mcp_video_to_3d")))
            return reconstruct_video_to_mesh_and_scene(
                Path(str(args["video_path"])),
                self.grid,
                self.spatial_cfg,
                o_dir,
            )
        if name == "harness_audit_commercial_schedule":
            o_dir = Path(str(args.get("out_dir") or (PKG_ROOT / "runs" / "mcp_domain_probes")))
            return run_commercial_arithmetic_probe(Path(str(args["target_path"])), o_dir, self.grid)
        if name == "harness_audit_skeletal_or_dfm_asset":
            o_dir = Path(str(args.get("out_dir") or (PKG_ROOT / "runs" / "mcp_domain_probes")))
            return run_skeletal_and_dfm_asset_probe(Path(str(args["target_path"])), o_dir, self.grid)
        if name == "harness_audit_a11y_or_browser_action":
            o_dir = Path(str(args.get("out_dir") or (PKG_ROOT / "runs" / "mcp_domain_probes")))
            return run_accessibility_and_action_probe(Path(str(args["target_path"])), o_dir, self.grid)
        if name == "harness_run_migration_or_restore_drill":
            o_dir = Path(str(args.get("out_dir") or (PKG_ROOT / "runs" / "mcp_domain_probes")))
            return run_migration_and_restore_probe(Path(str(args["target_path"])), o_dir, self.grid)
        if name == "harness_audit_formal_or_protocol_spec":
            o_dir = Path(str(args.get("out_dir") or (PKG_ROOT / "runs" / "mcp_domain_probes")))
            return run_formal_and_dimensional_probe(Path(str(args["target_path"])), o_dir, self.grid)
        if name == "harness_audit_eligibility_or_localization":
            o_dir = Path(str(args.get("out_dir") or (PKG_ROOT / "runs" / "mcp_domain_probes")))
            return run_eligibility_and_localization_probe(Path(str(args["target_path"])), o_dir, self.grid)
        if name == "harness_audit_supply_chain_or_ci":
            o_dir = Path(str(args.get("out_dir") or (PKG_ROOT / "runs" / "mcp_domain_probes")))
            return run_supply_chain_and_ci_probe(Path(str(args["target_path"])), o_dir, self.grid)
        if name == "harness_audit_sql_plan_or_crypto":
            o_dir = Path(str(args.get("out_dir") or (PKG_ROOT / "runs" / "mcp_domain_probes")))
            return run_query_plan_and_crypto_probe(Path(str(args["target_path"])), o_dir, self.grid)
        if name == "harness_audit_geospatial_or_table":
            o_dir = Path(str(args.get("out_dir") or (PKG_ROOT / "runs" / "mcp_domain_probes")))
            return run_geospatial_and_table_probe(Path(str(args["target_path"])), o_dir, self.grid)
        if name == "harness_audit_eval_voice_or_protocol":
            o_dir = Path(str(args.get("out_dir") or (PKG_ROOT / "runs" / "mcp_domain_probes")))
            return run_realtime_eval_and_protocol_probe(Path(str(args["target_path"])), o_dir, self.grid)
        if name == "harness_audit_iac_ledger_or_urdf":
            o_dir = Path(str(args.get("out_dir") or (PKG_ROOT / "runs" / "mcp_domain_probes")))
            return run_infra_ledger_and_urdf_probe(Path(str(args["target_path"])), o_dir, self.grid)
        if name == "harness_audit_ir_ab_or_kernel":
            o_dir = Path(str(args.get("out_dir") or (PKG_ROOT / "runs" / "mcp_domain_probes")))
            return run_ir_stats_and_differential_probe(Path(str(args["target_path"])), o_dir, self.grid)
        if name == "harness_case_init_and_add_lead":
            db_p = Path(str(args.get("db_path") or (PKG_ROOT / "state" / "persistent_cases.sqlite")))
            store = InvestigationStateStore(db_p, self.grid)
            try:
                cid = str(args["case_id"])
                case_rec = store.ensure_case(cid, str(args.get("scope_id") or f"case_{cid}"), str(args["title"]), str(args["question"]))
                h_added = [
                    store.add_hypothesis(
                        cid,
                        str(h["hypothesis_id"]),
                        str(h["statement"]),
                        is_null_hypothesis=bool(h.get("is_null_hypothesis", False)),
                        support_score=h.get("support_score"),
                        disconfirm_score=int(h.get("disconfirm_score") or 0),
                        open_unknowns=int(h.get("open_unknowns") if h.get("open_unknowns") is not None else 1),
                    )
                    for h in list(args.get("hypotheses") or [])
                ]
                l_added = [
                    store.add_lead(
                        cid,
                        str(l["lead_id"]),
                        str(l.get("lead_kind") or "primary_source"),
                        str(l["summary"]),
                        target_ref=str(l.get("target_ref") or ""),
                        parent_lead_id=str(l.get("parent_lead_id") or ""),
                        hop_depth=int(l.get("hop_depth") or 1),
                        priority=float(l.get("priority") or 1.0),
                        status=str(l.get("status") or "unexplored"),
                        watch_sha256=str(l.get("watch_sha256") or ""),
                    )
                    for l in list(args.get("leads") or [])
                ]
                return {"ok": True, "case": case_rec, "hypotheses_added": len(h_added), "leads_added": len(l_added)}
            finally:
                store.close()
        if name == "harness_case_record_evidence_and_contradiction":
            db_p = Path(str(args.get("db_path") or (PKG_ROOT / "state" / "persistent_cases.sqlite")))
            store = InvestigationStateStore(db_p, self.grid)
            try:
                cid = str(args["case_id"])
                ev_n = 0
                for ev in list(args.get("evidence_items") or []):
                    store.record_evidence(
                        cid,
                        str(ev["evidence_id"]),
                        str(ev["source_ref"]),
                        str(ev["statement"]),
                        provenance_tag=str(ev.get("provenance_tag") or "recorded"),
                        lead_id=str(ev.get("lead_id") or ""),
                        excerpt_ref=str(ev.get("excerpt_ref") or ""),
                        raw_content=str(ev.get("raw_content") or ""),
                        supersedes_evidence_id=str(ev.get("supersedes_evidence_id") or ""),
                        origin_host=str(ev.get("origin_host") or ""),
                    )
                    ev_n += 1
                c_n = 0
                for c in list(args.get("contradictions") or []):
                    store.record_contradiction(
                        cid,
                        str(c["contradiction_id"]),
                        str(c["evidence_a_id"]),
                        str(c["evidence_b_id"]),
                        str(c["description"]),
                        hop_depth=int(c.get("hop_depth") or 1),
                    )
                    c_n += 1
                d_n = 0
                for d in list(args.get("dead_ends") or []):
                    store.record_dead_end(
                        cid,
                        str(d["dead_end_id"]),
                        str(d["query_or_target"]),
                        str(d["reason"]),
                        strategy_used=str(d.get("strategy_used") or ""),
                        hop_depth=int(d.get("hop_depth") or 1),
                    )
                    d_n += 1
                return {"ok": True, "evidence_recorded": ev_n, "contradictions_recorded": c_n, "dead_ends_recorded": d_n}
            finally:
                store.close()
        if name == "harness_case_compile_wakeup_packet":
            db_p = Path(str(args.get("db_path") or (PKG_ROOT / "state" / "persistent_cases.sqlite")))
            o_dir = Path(str(args.get("out_dir") or (PKG_ROOT / "runs" / "mcp_case_wakeup")))
            store = InvestigationStateStore(db_p, self.grid)
            try:
                return store.compile_wakeup_packet(
                    str(args["case_id"]),
                    o_dir,
                    persistence_cfg=self.inv_persist_cfg,
                    stall_reason=str(args.get("stall_reason") or ""),
                )
            finally:
                store.close()
        if name == "harness_case_poll_watchlists":
            db_p = Path(str(args.get("db_path") or (PKG_ROOT / "state" / "persistent_cases.sqlite")))
            store = InvestigationStateStore(db_p, self.grid)
            try:
                return store.poll_watchlist_targets(str(args["case_id"]), force_due=bool(args.get("force_due", False)))
            finally:
                store.close()
        if name == "harness_audit_investigation_persistence":
            o_dir = Path(str(args.get("out_dir") or (PKG_ROOT / "runs" / "mcp_investigation_gate")))
            if args.get("target_path"):
                return run_investigation_persistence_probe(Path(str(args["target_path"])), o_dir, self.grid)
            db_p = Path(str(args.get("db_path") or (PKG_ROOT / "state" / "persistent_cases.sqlite")))
            store = InvestigationStateStore(db_p, self.grid)
            try:
                return evaluate_case_transition(store, str(args["case_id"]), o_dir, self.grid)
            finally:
                store.close()
        if name == "harness_5w1h_world_state_and_audit":
            tgt = Path(str(args["target_path"]))
            o_dir = Path(str(args.get("out_dir") or (PKG_ROOT / "runs" / "mcp_5w1h_audit")))
            doc = json.loads(tgt.read_text(encoding="utf-8"))
            out: dict[str, Any] = {
                "probe_result": run_spatiotemporal_5w1h_probe(tgt, o_dir, self.grid),
                "detected_conflicts": detect_spatiotemporal_conflicts(doc, self.grid),
                "question_lattice": generate_5w1h_question_lattice(doc, self.grid),
            }
            if args.get("target_time_utc"):
                out["world_state_snapshot"] = query_world_state_at(doc, str(args["target_time_utc"]))
            return out
        if name == "harness_build_multi_industry_5w1h_benchmark":
            o_dir = Path(str(args.get("out_dir") or (PKG_ROOT / "generated_artifacts" / "real_case_benchmarks")))
            return build_multi_industry_5w1h_benchmark_suite(self.real_case_corpus_cfg, o_dir, self.grid)
        if name == "harness_parse_transcript_and_causal_audit":
            o_dir = Path(str(args.get("out_dir") or (PKG_ROOT / "runs" / "mcp_transcript_causal")))
            if args.get("raw_text"):
                parsed = parse_verbatim_transcript_text(
                    str(args["raw_text"]),
                    str(args.get("exhibit_id") or "EXH-001"),
                    str(args.get("source_url") or ""),
                    self.grid,
                )
                return parsed
            tgt = Path(str(args["target_path"]))
            doc = json.loads(tgt.read_text(encoding="utf-8"))
            return {
                "probe_result": run_verbatim_transcript_and_causal_probe(tgt, o_dir, self.grid),
                "impeachment_contradictions": detect_cross_examination_contradictions(list(doc.get("turns") or [])),
                "causal_dag_audit": verify_causal_dag(list(doc.get("moments") or []), list(doc.get("causal_edges") or [])),
            }
        if name == "harness_run_24industry_benchmark_scorecard":
            o_dir = Path(str(args.get("out_dir") or (PKG_ROOT / "generated_artifacts" / "real_case_benchmarks")))
            return execute_multi_industry_benchmark_suite(self.real_case_corpus_cfg, o_dir, self.grid)
        if name == "harness_audit_benchmark_scorecard":
            o_dir = Path(str(args.get("out_dir") or (PKG_ROOT / "runs" / "mcp_scorecard_audit")))
            return run_benchmark_execution_scorecard_probe(Path(str(args["target_path"])), o_dir, self.grid)
        raise KeyError(f"Unknown tool: {name}")

    def serve_stdio(self) -> int:
        for line in sys.stdin:
            text = line.strip()
            if not text:
                continue
            try:
                msg = json.loads(text)
            except Exception:
                continue
            reply = self.handle_message(msg)
            if reply is not None:
                sys.stdout.write(json.dumps(reply) + "\n")
                sys.stdout.flush()
        return 0


if __name__ == "__main__":
    raise SystemExit(HarnessMcpServer().serve_stdio())
