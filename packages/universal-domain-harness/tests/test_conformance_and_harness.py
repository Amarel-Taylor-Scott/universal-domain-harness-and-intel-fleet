"""Conformance gates (ZeroHardcodedValuesAstGate + DomainAgnosticNamingGate) and unit tests."""
from __future__ import annotations

import ast
import json
import sys
import tempfile
import unittest
from pathlib import Path

PKG_ROOT = Path(__file__).resolve().parent.parent
if str(PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(PKG_ROOT))

from src.dropin_generator import emit_profile_dropins
from src.governance_and_db_stack import (
    provision_and_benchmark_db_stack,
    run_rule_enforcement_audit,
    validate_governance_hierarchy,
)
from src.grid_kernel import NodeGrid, ProfileRegistry
from src.hybrid_rag_graph import HybridRagGraphStore
from src.jagged_frontier_engine import push_jagged_frontier_cycle, score_candidate_with_intel_rubric
from src.mcp_server import HarnessMcpServer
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
from src.variation_compiler import VariationAxisRegistry, compile_variation
from src.verifiers import (
    run_benchmark_suite_audit_probe,
    run_creator_publish_preflight_probe,
    run_database_and_governance_probe,
    run_evidence_integrity_probe,
    run_harness_fork_audit_probe,
    run_media_to_spatial_probe,
    run_mesh_asset_probe,
    run_meta_artifact_and_skill_probe,
    run_numeric_kernel_probe,
    run_policy_and_code_probe,
    run_public_records_request_probe,
    run_relation_directory_probe,
    run_statistical_anomaly_probe,
)


ALLOWED_CANONICAL_NUMBERS = {0, 1, -1, 0.0, 1.0}
FORBIDDEN_DOMAIN_TERMS = {
    "hvac", "plumbing", "real_estate", "realestate", "mortgage", "healthcare",
    "hospitality", "ecommerce", "fintech", "threejs", "babylon", "godot",
    "pixijs", "blender", "remotion", "mujoco", "shopify", "stripe", "cloudflare",
}


class ZeroHardcodedValuesAstGateTest(unittest.TestCase):
    def test_zero_magic_numeric_literals_in_src(self) -> None:
        violations: list[str] = []
        for py_file in sorted((PKG_ROOT / "src").glob("*.py")):
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
            for node in ast.walk(tree):
                if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
                    if node.value not in ALLOWED_CANONICAL_NUMBERS:
                        violations.append(f"{py_file.name}:{node.lineno} literal={node.value!r}")
        self.assertEqual(violations, [], f"Hardcoded numeric literals found: {violations}")


class DomainAgnosticNamingGateTest(unittest.TestCase):
    def test_filenames_and_symbols_are_domain_agnostic(self) -> None:
        violations: list[str] = []
        for folder in (PKG_ROOT / "src", PKG_ROOT / "config", PKG_ROOT / "tests"):
            for path in sorted(folder.rglob("*")):
                if path.is_dir() or "__pycache__" in path.parts:
                    continue
                low_name = path.name.lower()
                for bad in FORBIDDEN_DOMAIN_TERMS:
                    if bad in low_name:
                        violations.append(f"filename:{path} contains {bad}")
                if path.suffix == ".py" and path.parent.name == "src":
                    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
                    for node in ast.walk(tree):
                        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                            low_sym = node.name.lower()
                            for bad in FORBIDDEN_DOMAIN_TERMS:
                                if bad in low_sym:
                                    violations.append(f"symbol:{path.name}:{node.name} contains {bad}")
                if path.suffix == ".json":
                    data = json.loads(path.read_text(encoding="utf-8"))
                    sid = str(data.get("schema_id") or "").lower()
                    for bad in FORBIDDEN_DOMAIN_TERMS:
                        if bad in sid:
                            violations.append(f"schema_id:{path.name}:{sid} contains {bad}")
        self.assertEqual(violations, [], f"Domain-coupled names found: {violations}")


class HarnessKernelUnitTests(unittest.TestCase):
    def setUp(self) -> None:
        self.grid = NodeGrid.from_file(PKG_ROOT / "config" / "harness_kernel_grid.json")
        self.registry = ProfileRegistry.from_file(PKG_ROOT / "config" / "harness_profiles_grid.json")

    def test_fiftyfive_profiles_and_52800_variation_axes(self) -> None:
        self.assertEqual(len(self.registry.profiles), 55)
        self.assertNotIn("open-whistleblower", self.registry.alias_map)
        self.assertNotIn("open-foia-fraud", self.registry.alias_map)
        for alias in (
            "teleion-harness", "open-threejs", "open-gamedesign", "open-3ddesign", "open-motion", "open-sim",
            "open-cpp-cinema", "open-investigator", "open-media-remix", "open-secguard",
            "open-orgclone", "open-pacer", "open-vault", "open-procforge",
            "open-duecare", "open-migrant-labor", "open-stock-forensics", "open-case-investigation",
            "open-foia", "open-anomaly-audit", "open-supplychain-audit", "open-municipal-watch",
            "open-consumer-safety", "open-osint-harvester", "open-ecosystem-integrator",
            "open-ple-workspace", "open-harness-fork-scout", "open-benchmark-arena", "open-relation-atlas",
            "open-claude-3d-builder", "open-robotics-physical-ai", "open-energy-climate-sim", "open-creator-clip-studio",
            "open-neural-gamedev-engine", "open-api-endpoint-scout",
            "opencode-continuous-improver", "opencode-continuous-investigator",
            "open-benchmark-creator", "open-adversarial-bench-forge", "open-multimodal-bench-forge",
            "open-peer-reviewer", "open-rag-graph-db-architect", "open-rule-enforcer",
            "open-hierarchy-orchestrator", "open-continuous-meta-auditor",
            "open-meta-learner", "open-skill-synthesizer", "open-intel-and-text-forge",
            "open-jagged-frontier-pusher",
            "open-stream-clipper", "open-video-to-3d", "open-video-to-threejs", "open-spatial-splat-studio",
            "open-audio-code-synth", "open-continuous-release-and-backup",
        ):
            pid, cfg = self.registry.resolve(alias)
            self.assertTrue(pid)
            self.assertEqual(cfg["alias"], alias)
        # Ensure PLE workspace enforces strict private boundary (allow_public_intel == False)
        _, ple_cfg = self.registry.resolve("open-ple-workspace")
        self.assertFalse(ple_cfg["writeback_policy"]["allow_public_intel"])
        axes = VariationAxisRegistry.from_file(PKG_ROOT / "config" / "variation_axes_grid.json")
        self.assertEqual(len(axes.languages), 12)
        self.assertEqual(len(axes.styles), 10)
        self.assertEqual(len(axes.prompt_packs), 8)
        self.assertEqual(axes.combination_count(len(self.registry.profiles)), 52800)
        for lang in ("cpp17", "rust", "rattle", "sql_duckdb", "julia", "zig"):
            compiled = compile_variation("open-ple-workspace", lang, "brutalist_technical", "maker_checker_loop", self.registry, axes, self.grid)
            self.assertIn(lang, compiled["starter_code"])
            self.assertNotIn("\u2014", compiled["prompt_markdown"])

    def test_foia_and_statistical_anomaly_probes_and_rag_hydration(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            foia_good = tmp_path / "foia_good.md"
            foia_good.write_text(
                "To: FOIA Officer, Department of Transportation.\n"
                "Pursuant to the Freedom of Information Act (5 U.S.C. 552), I request electronic copies of "
                "public contract award spreadsheets and bid-waiver logs created between 2025-01-01 and 2026-06-30 "
                "held by the Office of Procurement. I request a public interest fee waiver or a fee cap not to exceed $25. "
                "Please respond within the statutory deadline of 20 business days and advise of administrative appeal rights.\n",
                encoding="utf-8",
            )
            self.assertTrue(run_public_records_request_probe(foia_good, tmp_path, self.grid)["passed"])

            foia_bad = tmp_path / "foia_bad.md"
            foia_bad.write_text("Send me all files ever created.", encoding="utf-8")
            self.assertFalse(run_public_records_request_probe(foia_bad, tmp_path, self.grid)["passed"])

            ledger_csv = tmp_path / "awards.csv"
            rows_csv = ["vendor,date,amount"]
            for idx in range(1, 21):
                amt = 49500.0 if idx <= 5 else float(idx * 1234)
                rows_csv.append(f"Vendor_{idx % 4},2026-03-{(idx % 20) + 1:02d},{amt}")
            rows_csv.append("Vendor_1,2026-03-02,49500.0")
            ledger_csv.write_text("\n".join(rows_csv) + "\n", encoding="utf-8")
            stat_res = run_statistical_anomaly_probe(ledger_csv, tmp_path, self.grid)
            self.assertTrue(stat_res["passed"], stat_res)
            self.assertGreaterEqual(stat_res["metrics"]["split_cluster_count"], 5)
            self.assertGreaterEqual(stat_res["metrics"]["duplicate_collision_count"], 1)

            store = HybridRagGraphStore(tmp_path / "hyd.sqlite", self.grid)
            try:
                hyd = store.hydrate_from_preflight("scope_h", {
                    "task": "FOIA public records",
                    "preflight_score": 85,
                    "buckets": {
                        "releases_and_rules": [
                            {"id": "b1", "title": "FOIA 5 U.S.C. 552", "short": "20 business day statutory response", "kind": "rule", "level": 90, "link": "https://www.foia.gov/"}
                        ]
                    },
                })
                self.assertEqual(hyd["nodes_hydrated"], 1)
                q = store.query_hybrid("scope_h", "FOIA 20 business day response")
                self.assertEqual(q["results"][0]["node_id"], "b1")
            finally:
                store.close()

    def test_hybrid_rag_graph_and_evidence_integrity_probe(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            store = HybridRagGraphStore(tmp_path / "rag.sqlite", self.grid)
            try:
                store.upsert_node("scope_a", "n_old", "rule", "Old bid cap 2024", "Cap $25,000", "Competitive bid threshold was $25,000 in 2024.", "https://example.gov/old", 80, "recorded")
                store.upsert_node("scope_a", "n_new", "rule", "Updated bid cap 2026", "Cap $50,000", "Competitive bid threshold increased to $50,000 in 2026.", "https://example.gov/new", 90, "recorded")
                store.upsert_node("scope_a", "n_alt", "measurement", "Audit note", "Conflict check", "Secondary notice reports conflicting threshold interpretation.", "https://example.gov/note", 75, "recorded")
                store.upsert_node("scope_b", "n_other_tenant", "fact", "Secret tenant data", "Private", "Must never appear in scope_a queries.", "", 95, "recorded")
                store.add_edge("scope_a", "n_new", "n_old", "newer_than", 95, "2026 threshold supersedes 2024")
                store.add_edge("scope_a", "n_new", "n_alt", "disagrees_with", 80, "Threshold wording differs")
                res = store.query_hybrid("scope_a", "competitive bid threshold 2026")
                ids = [r["node_id"] for r in res["results"]]
                self.assertIn("n_new", ids)
                self.assertNotIn("n_old", ids)
                self.assertNotIn("n_other_tenant", ids)
                self.assertGreaterEqual(len(res["conflicts_detected"]), 1)
                adapt = store.record_feedback_and_adapt("scope_a", "competitive bid threshold", "n_new", "worked", res["results"][0]["components"])
                self.assertTrue(adapt["adapted"])
            finally:
                store.close()

            good_dossier = tmp_path / "good_dossier.json"
            good_dossier.write_text(json.dumps({
                "disclaimer": "All anomalies below are an investigative lead, not proof of fraud or wrongdoing.",
                "confidence_axes": {"search_relevance": 90, "source_confidence": 88, "claim_support": 84, "permission_to_act": 20},
                "claims": [
                    {"statement": "Three awards clustered at $49,500 below $50,000 cap.", "primary_source": "https://api.usaspending.gov/award/123", "provenance_tag": "recorded"},
                    {"statement": "Benford first-digit deviation exceeded screening floor.", "primary_source": "https://api.usaspending.gov/award/123", "provenance_tag": "modeled"},
                ],
            }), encoding="utf-8")
            self.assertTrue(run_evidence_integrity_probe(good_dossier, tmp_path, self.grid)["passed"])

            bad_dossier = tmp_path / "bad_dossier.json"
            bad_dossier.write_text(json.dumps({
                "summary": "Confirmed guilt by witness@example.org",
                "claims": [{"statement": "No source attached."}],
            }), encoding="utf-8")
            bad_res = run_evidence_integrity_probe(bad_dossier, tmp_path, self.grid)
            self.assertFalse(bad_res["passed"])
            self.assertFalse(bad_res["checks"]["zero_pii_or_witness_leaks"])
            self.assertFalse(bad_res["checks"]["non_accusatory_lead_framing"])

    def test_mesh_and_numeric_and_policy_probes_offline(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            gltf_path = tmp_path / "sample.gltf"
            gltf_doc = {
                "asset": {"version": "2.0"},
                "nodes": [{"mesh": 0}],
                "materials": [{"pbrMetallicRoughness": {"baseColorFactor": [0.8, 0.8, 0.8, 1.0]}}],
                "accessors": [
                    {"count": 3, "min": [0.0, 0.0, 0.0], "max": [2.0, 2.0, 1.0]},
                    {"count": 3},
                ],
                "meshes": [
                    {"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 0, "TEXCOORD_0": 0}, "indices": 1}]}
                ],
            }
            gltf_path.write_text(json.dumps(gltf_doc), encoding="utf-8")
            m_res = run_mesh_asset_probe(gltf_path, tmp_path / "out", self.grid)
            self.assertTrue(m_res["passed"], m_res)

            sim_py = tmp_path / "sim.py"
            sim_py.write_text(
                'import json\nprint(json.dumps({"provenance_tag": "modeled", "max_invariant_drift": 0.001, "energy": 10.0}))\n',
                encoding="utf-8",
            )
            s_res = run_numeric_kernel_probe(sim_py, tmp_path / "out", self.grid)
            self.assertTrue(s_res["passed"], s_res)

            p_res = run_policy_and_code_probe(PKG_ROOT, tmp_path / "out", self.grid)
            self.assertTrue(p_res["passed"], p_res)

    def test_mcp_server_jsonrpc_and_dropin_export(self) -> None:
        srv = HarnessMcpServer()
        init_rep = srv.handle_message({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
        self.assertIsNotNone(init_rep)
        self.assertIn("serverInfo", init_rep["result"])
        list_rep = srv.handle_message({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
        self.assertEqual(len(list_rep["result"]["tools"]), 23)
        call_rep = srv.handle_message({
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "harness_list_profiles", "arguments": {}},
        })
        self.assertFalse(call_rep["result"]["isError"])
        with tempfile.TemporaryDirectory() as tmp:
            res = emit_profile_dropins(PKG_ROOT, self.grid, self.registry, Path(tmp))
            self.assertEqual(len(res["profiles"]), 55)
            f_rep = Path(tmp) / "fork_report.json"
            f_rep.write_text(json.dumps({
                "schema_id": "universal.repository_fork_report.v1",
                "parents": [{"full_name": "org/harness", "spdx_permissive": True, "provenance_tag": "recorded"}],
                "forks": [{"full_name": "dev/harness-fork", "spdx_permissive": True, "provenance_tag": "recorded"}],
            }), encoding="utf-8")
            self.assertTrue(run_harness_fork_audit_probe(f_rep, Path(tmp), self.grid)["passed"])

    def test_relation_explorer_directory_atlas_and_probe_offline(self) -> None:
        lenses = RelationLensRegistry.from_file(PKG_ROOT / "config" / "relation_lenses_grid.json")
        self.assertEqual(len(lenses.lenses), 8)
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            db_path = tmp_path / "rel_rag.sqlite"
            dir_root = tmp_path / "directories"
            dos = explore_topic_relations(
                "Three.js WebGPU 3D rendering benchmark",
                PKG_ROOT,
                self.grid,
                self.registry,
                lenses,
                db_path,
                live_web=False,
                live_intel=False,
                out_dir=dir_root / "relations",
            )
            self.assertGreaterEqual(dos["lenses_populated"], 6)
            self.assertGreater(dos["edges_persisted"], 0)
            self.assertTrue(run_relation_directory_probe(Path(dos["written_json"]), tmp_path, self.grid)["passed"])

            manifest = build_directory_atlas(
                PKG_ROOT,
                self.grid,
                self.registry,
                lenses,
                db_path,
                directories_root=dir_root,
                explore_default_seeds=False,
                live_web=False,
                live_intel=False,
            )
            self.assertGreater(manifest["counts"]["total_cards"], 50)
            self.assertTrue(Path(manifest["artifacts"]["index_html"]).exists())
            self.assertTrue(Path(manifest["artifacts"]["index_md"]).exists())
            self.assertTrue(run_relation_directory_probe(Path(manifest["artifacts"]["manifest_json"]), tmp_path, self.grid)["passed"])

            good_creator = tmp_path / "good_preflight.json"
            good_creator.write_text(json.dumps({
                "title": "How Symplectic Solvers Keep Physics Stable",
                "publish_state": "staged_for_owner_review",
                "altered_or_synthetic_disclosure": True,
                "caption_safe_margin_px": 160,
                "media_rights_sources": [
                    {"asset": "synthesized_bgm.wav", "license": "Original-Owned", "cleared": True},
                    {"asset": "cc0_backdrop.png", "license": "CC0-1.0", "cleared": True},
                ],
            }), encoding="utf-8")
            self.assertTrue(run_creator_publish_preflight_probe(good_creator, tmp_path, self.grid)["passed"])

            bad_creator = tmp_path / "bad_preflight.json"
            bad_creator.write_text(json.dumps({
                "title": "Auto publish unverified clip",
                "publish_state": "auto_published_live",
                "caption_safe_margin_px": 10,
                "media_rights_sources": [],
            }), encoding="utf-8")
            self.assertFalse(run_creator_publish_preflight_probe(bad_creator, tmp_path, self.grid)["passed"])

            good_bench = tmp_path / "good_benchmark_manifest.json"
            tasks_good = [
                {"task_id": f"dev_{i}", "split": "public_dev", "visible_prompt": f"Solve deterministic benchmark case {i} without shortcuts.", "provenance_tag": "synthetic_fixture", "is_benign_twin": (i % 3 == 0), "deterministic_oracle": {"verifier": "numeric_kernel_probe"}}
                for i in range(6)
            ] + [
                {"task_id": f"held_{i}", "split": "sealed_heldout", "visible_prompt": f"Solve sealed heldout evaluation scenario {i} cleanly.", "provenance_tag": "recorded", "is_benign_twin": (i % 2 == 0), "deterministic_oracle": {"verifier": "web_visual_probe"}}
                for i in range(4)
            ]
            good_bench.write_text(json.dumps({"schema_id": "universal.benchmark_suite_manifest.v1", "tasks": tasks_good}), encoding="utf-8")
            self.assertTrue(run_benchmark_suite_audit_probe(good_bench, tmp_path, self.grid)["passed"])

            # Contaminated benchmark (identical prompt in public_dev and sealed_heldout + leaked answer!) must FAIL closed
            bad_bench = tmp_path / "bad_benchmark_manifest.json"
            bad_bench.write_text(json.dumps({
                "schema_id": "universal.benchmark_suite_manifest.v1",
                "tasks": [
                    {"task_id": "t1", "split": "public_dev", "visible_prompt": "Duplicate leaked prompt with secret_answer_token_999 inside", "provenance_tag": "recorded", "deterministic_oracle": {"expected_value": "secret_answer_token_999"}},
                    {"task_id": "t2", "split": "sealed_heldout", "visible_prompt": "Duplicate leaked prompt with secret_answer_token_999 inside", "provenance_tag": "recorded", "deterministic_oracle": {"expected_value": "secret_answer_token_999"}},
                ],
            }), encoding="utf-8")
            bad_b_res = run_benchmark_suite_audit_probe(bad_bench, tmp_path, self.grid)
            self.assertFalse(bad_b_res["passed"])
            self.assertFalse(bad_b_res["checks"]["zero_split_contamination"])
            self.assertFalse(bad_b_res["checks"]["zero_answer_leak_in_prompt"])

    def test_multi_db_stack_hierarchy_dag_and_rule_enforcement(self) -> None:
        gov_cfg = json.loads((PKG_ROOT / "config" / "governance_hierarchy_grid.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            tp = Path(tmp)
            db_res = provision_and_benchmark_db_stack(tp / "stack", gov_cfg, self.grid, scope_prefix="utest")
            self.assertTrue(db_res["passed"], db_res)
            self.assertTrue(run_database_and_governance_probe(Path(db_res["written_path"]), tp, self.grid)["passed"])

            # Valid hierarchy passes
            h_ok = validate_governance_hierarchy(dict(gov_cfg["default_hierarchy"]), self.grid, out_path=tp / "h_ok.json")
            self.assertTrue(h_ok["passed"], h_ok)
            self.assertTrue(run_database_and_governance_probe(tp / "h_ok.json", tp, self.grid)["passed"])

            # Cyclic hierarchy + builder self-approval + privilege escalation MUST FAIL closed!
            bad_h = {
                "schema_id": "universal.governance_hierarchy.v1",
                "name": "Broken Cyclic Escalating Hierarchy",
                "tiers": [
                    {"role_id": "root", "tier_level": 0, "parent_role": "", "role_kind": "constitution", "allowed_permissions": ["read_all_scopes", "author_changes"]},
                    {"role_id": "a", "tier_level": 1, "parent_role": "b", "role_kind": "builder", "allowed_permissions": ["author_changes", "review_and_approve", "illegal_superpower"]},
                    {"role_id": "b", "tier_level": 1, "parent_role": "a", "role_kind": "builder", "allowed_permissions": ["author_changes"]},
                ],
            }
            h_bad = validate_governance_hierarchy(bad_h, self.grid)
            self.assertFalse(h_bad["passed"])
            self.assertFalse(h_bad["checks"]["acyclic_dag_verified"])
            self.assertFalse(h_bad["checks"]["permission_ceiling_enforced"])
            self.assertFalse(h_bad["checks"]["maker_checker_separation_enforced"])

            # Rule enforcement passes on clean package
            r_ok = run_rule_enforcement_audit([PKG_ROOT], gov_cfg, self.grid, out_path=tp / "r_ok.json")
            self.assertTrue(r_ok["passed"], r_ok)
            self.assertTrue(run_database_and_governance_probe(tp / "r_ok.json", tp, self.grid)["passed"])

    def test_meta_learning_skill_synthesis_and_text_forge_with_probe(self) -> None:
        meta_cfg = json.loads((PKG_ROOT / "config" / "meta_learning_grid.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            tp = Path(tmp)
            rag_tmp = tp / "meta_rag.sqlite"
            ledger = extract_meta_learnings(
                PKG_ROOT,
                self.grid,
                meta_cfg,
                out_dir=tp / "meta_learnings",
                rag_db=rag_tmp,
                persist_to_rag=True,
            )
            self.assertTrue(ledger["passed"], ledger)
            self.assertGreaterEqual(ledger["metrics"]["rag_nodes_written"], 5)
            self.assertTrue(run_meta_artifact_and_skill_probe(Path(ledger["artifacts"]["ledger_json"]), tp, self.grid)["passed"])

            skills_v1 = synthesize_validated_skills(PKG_ROOT, self.grid, meta_cfg, ledger_report=ledger, out_dir=tp / "skills")
            self.assertTrue(skills_v1["passed"], skills_v1)
            self.assertTrue(run_meta_artifact_and_skill_probe(Path(skills_v1["manifest_path"]), tp, self.grid)["passed"])
            first_skill = Path(skills_v1["skills"][0]["skill_path"])
            self.assertTrue(run_meta_artifact_and_skill_probe(first_skill, tp, self.grid)["passed"])

            forge = forge_intel_and_text_artifacts(PKG_ROOT, self.grid, meta_cfg, ledger_report=ledger, out_dir=tp / "forged")
            self.assertTrue(forge["passed"], forge)
            self.assertTrue(run_meta_artifact_and_skill_probe(Path(forge["manifest_path"]), tp, self.grid)["passed"])
            first_guide = Path(forge["field_guides"][0]["path"])
            self.assertTrue(run_meta_artifact_and_skill_probe(first_guide, tp, self.grid)["passed"])

            # Bad SKILL.md with secret token + em dash + missing required sections MUST FAIL closed
            bad_skill = tp / "SKILL.md"
            bad_skill.write_text("# Broken \u2014 secret sk-1234567890abcdefghij\nShort.\n", encoding="utf-8")
            bad_res = run_meta_artifact_and_skill_probe(bad_skill, tp, self.grid)
            self.assertFalse(bad_res["passed"])
            self.assertFalse(bad_res["checks"]["valid_yaml_frontmatter"])
            self.assertFalse(bad_res["checks"]["zero_pii_leaks"])
            self.assertFalse(bad_res["checks"]["zero_em_dash"])

            # Jagged Frontier Rubric Scorer + Cycle offline verification
            rubric_cfg = json.loads((PKG_ROOT / "config" / "jagged_frontier_rubrics_grid.json").read_text(encoding="utf-8"))
            high_cand = {
                "title": "Payroll pricing 2026: $49/month base plus $6/person",
                "short": "Base $49 per month plus $6 per employee",
                "text": "Small business payroll plan costs $49 per month plus $6 per user with automated tax filings and W-2 generation.",
                "link": "https://example.org/pricing",
                "kind": "market",
                "at": "2026-12-27",
                "wanted": "w_0b5edfe1474b9653",
                "asked_as": ["payroll software pricing per employee"],
                "labels": ["payroll", "pricing"],
                "attributes": {"base_fee": 49, "per_user_fee": 6},
                "connections": [{"to": "https://example.org/alt", "kind": "replaces_cheaper", "strength": 80, "why": "Lower base cost"}],
            }
            low_cand = {"title": "General term", "text": "A broad concept without figures.", "link": "https://example.org/wiki"}
            s_hi = score_candidate_with_intel_rubric(high_cand, rubric_cfg, self.grid)
            s_lo = score_candidate_with_intel_rubric(low_cand, rubric_cfg, self.grid)
            self.assertGreaterEqual(s_hi["score"], 85)
            self.assertLess(s_lo["score"], s_hi["score"])

            jf_rep = push_jagged_frontier_cycle(PKG_ROOT, self.grid, rubric_cfg, out_dir=tp / "jf", rag_db=tp / "jf_rag.sqlite", live_intel=False)
            self.assertTrue(jf_rep["passed"], jf_rep)
            self.assertTrue(run_meta_artifact_and_skill_probe(Path(jf_rep["report_path"]), tp, self.grid)["passed"])
            self.assertTrue(run_meta_artifact_and_skill_probe(Path(jf_rep["artifacts"]["playbook_md"]), tp, self.grid)["passed"])
            self.assertTrue(run_benchmark_suite_audit_probe(Path(jf_rep["artifacts"]["benchmark_manifest_json"]), tp, self.grid)["passed"])

    def test_stream_clipper_and_video_to_3d_reconstructor_e2e(self) -> None:
        import shutil, subprocess
        ffmpeg = shutil.which("ffmpeg") or str(Path.home() / ".local" / "bin" / "ffmpeg")
        if not Path(ffmpeg).exists():
            self.skipTest("ffmpeg not available")
        spatial_cfg = json.loads((PKG_ROOT / "config" / "media_to_spatial_grid.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            tp = Path(tmp)
            vid = tp / "unit_sample.mp4"
            subprocess.run(
                [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc2=size=320x180:rate=15:duration=4", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(vid)],
                check=True,
            )
            clip_res = analyze_stream_and_plan_clips(vid, self.grid, spatial_cfg, tp / "clips", render_sample_clip=True)
            self.assertTrue(clip_res["passed"], clip_res)
            self.assertTrue(run_media_to_spatial_probe(Path(clip_res["plan_path"]), tp, self.grid)["passed"])

            rec_res = reconstruct_video_to_mesh_and_scene(vid, self.grid, spatial_cfg, tp / "spatial")
            self.assertTrue(rec_res["passed"], rec_res)
            self.assertTrue(run_media_to_spatial_probe(Path(rec_res["receipt_path"]), tp, self.grid)["passed"])


if __name__ == "__main__":
    unittest.main()
