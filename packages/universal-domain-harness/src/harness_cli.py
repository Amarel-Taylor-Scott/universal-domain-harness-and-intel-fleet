#!/usr/bin/env python3
"""Unified CLI for the Universal Domain Harness Engine and all declarative packs."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PKG_ROOT = Path(__file__).resolve().parent.parent
if str(PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(PKG_ROOT))

from src.dropin_generator import emit_profile_dropins
from src.fork_scout import scout_harnesses_and_forks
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
from src.relation_atlas import RelationLensRegistry, build_directory_atlas, explore_topic_relations
from src.variation_compiler import VariationAxisRegistry, compile_variation, export_curated_variations


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Universal retrieval-first, headless-verified domain harness CLI.")
    parser.add_argument(
        "command",
        choices=[
            "list-profiles",
            "list-axes",
            "preflight",
            "brief",
            "verify",
            "run-cycle",
            "emit-dropins",
            "compile-variation",
            "export-variations",
            "rag-ingest",
            "rag-query",
            "rag-hydrate",
            "scout-forks",
            "explore-relations",
            "build-directories",
            "setup-db-stack",
            "validate-hierarchy",
            "enforce-rules",
            "extract-meta-learnings",
            "synthesize-skills",
            "forge-intel-text",
            "push-jagged-frontier",
            "clip-stream",
            "video-to-3d",
        ],
    )
    parser.add_argument("--profile", default="teleion-harness", help="Profile ID or CLI alias.")
    parser.add_argument("--scope", default="public_intel", help="Isolation scope_id for local Hybrid RAG + Graph.")
    parser.add_argument("--rag-db", default=str(PKG_ROOT / "state" / "hybrid_rag_graph.sqlite"), help="Path to local Hybrid RAG + Graph SQLite store.")
    parser.add_argument("--lang", default="python", help="Language runtime axis (python, typescript, cpp17, rust, rattle, gdscript, go, glsl_wgsl, bash_posix).")
    parser.add_argument("--style", default="editorial_minimal", help="Style axis ID.")
    parser.add_argument("--pack", default="maker_checker_loop", help="Prompt pack mode ID.")
    parser.add_argument("--task", default="", help="Task prompt for preflight and brief generation.")
    parser.add_argument("--target", default="", help="Local file or directory path to verify.")
    parser.add_argument("--out", default=str(PKG_ROOT / "runs" / "latest"), help="Output directory for receipts and contact sheets.")
    parser.add_argument("--skip-preflight", action="store_true", help="Skip network preflight during offline verification.")
    parser.add_argument("--live-web", action="store_true", help="Query live public APIs (GitHub, OpenAlex, Wikipedia) during relation exploration.")
    parser.add_argument("--explore-seeds", action="store_true", help="Explore all default atlas seeds when building directories.")
    parser.add_argument("--category", default="General", help="Category label for explored relation dossiers.")
    parser.add_argument("--kernel-grid", default=str(PKG_ROOT / "config" / "harness_kernel_grid.json"))
    parser.add_argument("--profiles-grid", default=str(PKG_ROOT / "config" / "harness_profiles_grid.json"))
    parser.add_argument("--axes-grid", default=str(PKG_ROOT / "config" / "variation_axes_grid.json"))
    parser.add_argument("--lenses-grid", default=str(PKG_ROOT / "config" / "relation_lenses_grid.json"))
    parser.add_argument("--gov-grid", default=str(PKG_ROOT / "config" / "governance_hierarchy_grid.json"))
    parser.add_argument("--meta-grid", default=str(PKG_ROOT / "config" / "meta_learning_grid.json"))
    parser.add_argument("--rubric-grid", default=str(PKG_ROOT / "config" / "jagged_frontier_rubrics_grid.json"))
    parser.add_argument("--spatial-grid", default=str(PKG_ROOT / "config" / "media_to_spatial_grid.json"))
    args = parser.parse_args(argv)

    grid = NodeGrid.from_file(Path(args.kernel_grid))
    registry = ProfileRegistry.from_file(Path(args.profiles_grid))
    axes = VariationAxisRegistry.from_file(Path(args.axes_grid))
    lenses = RelationLensRegistry.from_file(Path(args.lenses_grid))
    gov_cfg = json.loads(Path(args.gov_grid).read_text(encoding="utf-8"))
    meta_cfg = json.loads(Path(args.meta_grid).read_text(encoding="utf-8"))
    rubric_cfg = json.loads(Path(args.rubric_grid).read_text(encoding="utf-8"))
    spatial_cfg = json.loads(Path(args.spatial_grid).read_text(encoding="utf-8"))
    engine = UniversalHarnessEngine(grid, registry)

    if args.command == "list-profiles":
        print(json.dumps({"profiles": registry.list_summaries()}, indent=1))
        return 0
    if args.command == "list-axes":
        out = axes.list_axes()
        out["total_profiles"] = len(registry.profiles)
        out["total_combinations"] = axes.combination_count(len(registry.profiles))
        print(json.dumps(out, indent=1))
        return 0
    if args.command == "emit-dropins":
        res = emit_profile_dropins(PKG_ROOT, grid, registry, PKG_ROOT / "exports")
        print(json.dumps(res, indent=1))
        return 0
    if args.command == "compile-variation":
        res = compile_variation(
            args.profile,
            args.lang,
            args.style,
            args.pack,
            registry,
            axes,
            grid,
            out_dir=Path(args.out),
        )
        print(json.dumps({"ok": True, "manifest": res["manifest"], "written_files": res["written_files"]}, indent=1))
        return 0
    if args.command == "export-variations":
        res = export_curated_variations(registry, axes, grid, PKG_ROOT / "exports" / "variations")
        print(json.dumps(res, indent=1))
        return 0
    if args.command == "rag-ingest":
        store = HybridRagGraphStore(Path(args.rag_db), grid)
        try:
            payload = json.loads(Path(args.target).read_text(encoding="utf-8"))
            nodes = list(payload.get("nodes") or ([payload] if "node_id" in payload else []))
            edges = list(payload.get("edges") or [])
            for n in nodes:
                store.upsert_node(
                    args.scope,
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
            for e in edges:
                store.add_edge(
                    args.scope,
                    str(e["from_node"]),
                    str(e["to_node"]),
                    str(e.get("edge_kind", "related_to")),
                    strength=e.get("strength"),
                    why=str(e.get("why", "")),
                )
            print(json.dumps({"ok": True, "ingested_nodes": len(nodes), "ingested_edges": len(edges), "stats": store.stats()}, indent=1))
            return 0
        finally:
            store.close()
    if args.command == "rag-query":
        store = HybridRagGraphStore(Path(args.rag_db), grid)
        try:
            res = store.query_hybrid(args.scope, args.task)
            print(json.dumps(res, indent=1))
            return 0
        finally:
            store.close()
    if args.command == "rag-hydrate":
        pf = engine.run_preflight(args.profile, args.task)
        store = HybridRagGraphStore(Path(args.rag_db), grid)
        try:
            hyd = store.hydrate_from_preflight(args.scope, pf["preflight"])
            q_res = store.query_hybrid(args.scope, args.task)
            print(json.dumps({"ok": True, "hydrated": hyd, "sample_top_hits": q_res["results"][: grid.get_int("rag_graph_max_hops") + 1]}, indent=1))
            return 0
        finally:
            store.close()
    if args.command == "scout-forks":
        out_file = Path(args.out) / "fork_scout_report.json"
        res = scout_harnesses_and_forks(
            args.task or "coding agent harness MCP",
            grid,
            out_path=out_file,
            rag_db_path=Path(args.rag_db),
            scope_id=args.scope,
        )
        print(json.dumps(res, indent=1))
        return 0
    if args.command == "explore-relations":
        out_dir = Path(args.out) if args.out != str(PKG_ROOT / "runs" / "latest") else (PKG_ROOT / "directories" / "relations")
        res = explore_topic_relations(
            args.task or "Three.js WebGPU 3D rendering",
            PKG_ROOT,
            grid,
            registry,
            lenses,
            Path(args.rag_db),
            scope_id=args.scope if args.scope != "public_intel" else "relation_atlas",
            live_web=args.live_web,
            live_intel=not args.skip_preflight,
            out_dir=out_dir,
            category=args.category,
        )
        print(json.dumps(res, indent=1))
        return 0
    if args.command == "build-directories":
        dir_root = Path(args.out) if args.out != str(PKG_ROOT / "runs" / "latest") else (PKG_ROOT / "directories")
        res = build_directory_atlas(
            PKG_ROOT,
            grid,
            registry,
            lenses,
            Path(args.rag_db),
            directories_root=dir_root,
            explore_default_seeds=args.explore_seeds,
            live_web=args.live_web,
            live_intel=not args.skip_preflight,
        )
        print(json.dumps(res, indent=1))
        return 0
    if args.command == "setup-db-stack":
        res = provision_and_benchmark_db_stack(Path(args.out), gov_cfg, grid, scope_prefix=args.scope)
        print(json.dumps(res, indent=1))
        return 0 if res.get("passed") else 1
    if args.command == "validate-hierarchy":
        h_doc = json.loads(Path(args.target).read_text(encoding="utf-8")) if args.target else dict(gov_cfg.get("default_hierarchy") or {})
        out_file = Path(args.out) / "governance_hierarchy_audit.json"
        res = validate_governance_hierarchy(h_doc, grid, out_path=out_file)
        print(json.dumps(res, indent=1))
        return 0 if res.get("passed") else 1
    if args.command == "enforce-rules":
        targets = [Path(t.strip()) for t in args.target.split(",") if t.strip()] if args.target else [PKG_ROOT]
        out_file = Path(args.out) / "rule_enforcement_receipt.json"
        res = run_rule_enforcement_audit(targets, gov_cfg, grid, out_path=out_file)
        print(json.dumps(res, indent=1))
        return 0 if res.get("passed") else 1
    if args.command == "extract-meta-learnings":
        m_out = Path(args.out) if args.out != str(PKG_ROOT / "runs" / "latest") else (PKG_ROOT / "generated_artifacts" / "meta_learnings")
        res = extract_meta_learnings(PKG_ROOT, grid, meta_cfg, out_dir=m_out, rag_db=Path(args.rag_db))
        print(json.dumps({"ok": res["passed"], "metrics": res["metrics"], "artifacts": res["artifacts"], "sha256": res["sha256"]}, indent=1))
        return 0 if res.get("passed") else 1
    if args.command == "synthesize-skills":
        s_out = Path(args.out) if args.out != str(PKG_ROOT / "runs" / "latest") else (PKG_ROOT / "generated_artifacts" / "skills")
        res = synthesize_validated_skills(PKG_ROOT, grid, meta_cfg, out_dir=s_out)
        print(json.dumps({"ok": res["passed"], "metrics": res["metrics"], "manifest_path": res["manifest_path"], "skills": [s["slug"] for s in res["skills"]]}, indent=1))
        return 0 if res.get("passed") else 1
    if args.command == "forge-intel-text":
        f_out = Path(args.out) if args.out != str(PKG_ROOT / "runs" / "latest") else (PKG_ROOT / "generated_artifacts")
        res = forge_intel_and_text_artifacts(PKG_ROOT, grid, meta_cfg, out_dir=f_out)
        print(json.dumps({"ok": res["passed"], "metrics": res["metrics"], "manifest_path": res["manifest_path"]}, indent=1))
        return 0 if res.get("passed") else 1
    if args.command == "push-jagged-frontier":
        jf_out = Path(args.out) if args.out != str(PKG_ROOT / "runs" / "latest") else (PKG_ROOT / "generated_artifacts" / "jagged_frontier")
        res = push_jagged_frontier_cycle(PKG_ROOT, grid, rubric_cfg, out_dir=jf_out, rag_db=Path(args.rag_db), live_intel=not args.skip_preflight)
        print(json.dumps({"ok": res["passed"], "metrics": res["metrics"], "report_path": res["report_path"], "artifacts": res["artifacts"]}, indent=1))
        return 0 if res.get("passed") else 1
    if args.command == "clip-stream":
        res = analyze_stream_and_plan_clips(Path(args.target), grid, spatial_cfg, Path(args.out), render_sample_clip=True)
        print(json.dumps({"ok": res["passed"], "metrics": res["metrics"], "plan_path": res["plan_path"], "artifacts": res["artifacts"]}, indent=1))
        return 0 if res.get("passed") else 1
    if args.command == "video-to-3d":
        res = reconstruct_video_to_mesh_and_scene(Path(args.target), grid, spatial_cfg, Path(args.out))
        print(json.dumps({"ok": res["passed"], "metrics": res["metrics"], "receipt_path": res["receipt_path"], "artifacts": res["artifacts"]}, indent=1))
        return 0 if res.get("passed") else 1
    if args.command == "preflight":
        res = engine.run_preflight(args.profile, args.task)
        print(json.dumps(res, indent=1))
        return 0
    if args.command == "brief":
        res = engine.build_synthesis_brief(args.profile, args.task)
        print(res["brief_markdown"])
        return 0
    if args.command == "verify":
        res = engine.run_verification(args.profile, Path(args.target), Path(args.out))
        print(json.dumps(res, indent=1))
        return 0 if res.get("passed") else 1
    if args.command == "run-cycle":
        res = engine.run_full_cycle(
            args.profile,
            args.task,
            Path(args.target),
            Path(args.out),
            skip_preflight=args.skip_preflight,
        )
        print(json.dumps(res, indent=1))
        return 0 if res.get("passed") else 1
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
