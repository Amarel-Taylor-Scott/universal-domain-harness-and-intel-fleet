"""Conformance gates (ZeroHardcodedValuesAstGate + DomainAgnosticNamingGate) and unit tests."""
from __future__ import annotations

import ast
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PKG_ROOT = Path(__file__).resolve().parent.parent
if str(PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(PKG_ROOT))

from src.grid_kernel import NodeGrid
from src.improver_daemon import (
    compute_composite_quality,
    generate_systemd_units,
    run_improvement_campaign,
    select_next_track_adaptive,
    should_keep_pass,
)
from src.opencode_driver import install_opencode_fork_overlay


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


class ContinuousImproverUnitTests(unittest.TestCase):
    def setUp(self) -> None:
        self.grid = NodeGrid.from_file(PKG_ROOT / "config" / "continuous_improver_grid.json")
        self.tracks = json.loads((PKG_ROOT / "config" / "improvement_tracks_grid.json").read_text(encoding="utf-8"))

    def test_opencode_overlay_and_systemd_units(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp) / "proj"
            ws.mkdir()
            res = install_opencode_fork_overlay(PKG_ROOT, ws)
            self.assertTrue(res["ok"])
            self.assertTrue((ws / ".opencode" / "opencode.jsonc").exists())
            self.assertTrue((ws / ".opencode" / "agent" / "surface-polisher.md").exists())
            self.assertTrue((ws / ".opencode" / "agent" / "continuous-investigator.md").exists())
            self.assertTrue((ws / ".opencode" / "agent" / "peer-reviewer.md").exists())
            self.assertTrue((ws / ".opencode" / "agent" / "db-rag-architect.md").exists())
            self.assertTrue((ws / ".opencode" / "agent" / "rule-hierarchy-enforcer.md").exists())
            self.assertTrue((ws / ".opencode" / "agent" / "benchmark-architect.md").exists())
            self.assertTrue((ws / ".opencode" / "agent" / "meta-skill-synthesizer.md").exists())
            self.assertTrue((ws / ".opencode" / "agent" / "jagged-frontier-pusher.md").exists())
            self.assertTrue((ws / ".opencode" / "agent" / "media-to-3d-reconstructor.md").exists())
            self.assertTrue((ws / ".opencode" / "agent" / "audio-code-and-release-ops.md").exists())
            self.assertTrue((ws / ".opencode" / "agent" / "pricebook-and-cost-auditor.md").exists())
            self.assertTrue((ws / ".opencode" / "agent" / "formal-hardware-and-rig-engineer.md").exists())
            self.assertTrue((ws / ".opencode" / "agent" / "a11y-migration-and-chaos-sre.md").exists())
            self.assertTrue((ws / ".opencode" / "agent" / "supply-chain-edge-ci-guard.md").exists())
            self.assertTrue((ws / ".opencode" / "agent" / "sql-crypto-and-geo-auditor.md").exists())
            self.assertTrue((ws / ".opencode" / "agent" / "voice-eval-and-protocol-architect.md").exists())
            self.assertTrue((ws / ".opencode" / "agent" / "iac-ledger-and-urdf-guard.md").exists())
            self.assertTrue((ws / ".opencode" / "agent" / "ir-stats-and-kernel-prover.md").exists())
            self.assertTrue((ws / ".opencode" / "agent" / "redteam-hypothesis-falsifier.md").exists())
            self.assertTrue((ws / ".opencode" / "agent" / "watchlist-case-gatekeeper.md").exists())
            self.assertTrue((ws / ".opencode" / "agent" / "spatiotemporal-5w1h-analyst.md").exists())
            self.assertTrue((ws / ".opencode" / "agent" / "verbatim-transcript-impeacher.md").exists())
            self.assertTrue((ws / ".opencode" / "agent" / "multi-industry-benchmark-calibrator.md").exists())
            self.assertTrue((ws / ".opencode" / "plugins" / "continuous-improver-guard.ts").exists())
            self.assertEqual(len(self.tracks["profiles"]), 25)
            self.assertIn("continuous_meta_skill_factory", self.tracks["profiles"])
            self.assertIn("continuous_jagged_frontier_pusher", self.tracks["profiles"])
            self.assertIn("continuous_media_to_3d_reconstructor", self.tracks["profiles"])
            self.assertIn("continuous_audio_and_release_ops", self.tracks["profiles"])
            self.assertIn("continuous_pricebook_and_cost_auditor", self.tracks["profiles"])
            self.assertIn("continuous_formal_hardware_and_rig_engineer", self.tracks["profiles"])
            self.assertIn("continuous_a11y_migration_and_chaos_sre", self.tracks["profiles"])
            self.assertIn("continuous_supply_chain_edge_ci_guard", self.tracks["profiles"])
            self.assertIn("continuous_sql_crypto_and_geo_auditor", self.tracks["profiles"])
            self.assertIn("continuous_voice_eval_and_protocol_architect", self.tracks["profiles"])
            self.assertIn("continuous_iac_ledger_and_urdf_guard", self.tracks["profiles"])
            self.assertIn("continuous_ir_stats_and_kernel_prover", self.tracks["profiles"])
            self.assertIn("continuous_redteam_hypothesis_falsifier", self.tracks["profiles"])
            self.assertIn("continuous_watchlist_case_gatekeeper", self.tracks["profiles"])
            self.assertIn("continuous_spatiotemporal_5w1h_analyst", self.tracks["profiles"])
            self.assertIn("continuous_verbatim_transcript_impeacher", self.tracks["profiles"])
            self.assertIn("continuous_multi_industry_benchmark_calibrator", self.tracks["profiles"])

            tracks = [{"track_id": "stalled_track"}, {"track_id": "winning_track"}]
            yields = {
                "stalled_track": {"kept": 0, "reverted": 5, "avg_delta": -10.0},
                "winning_track": {"kept": 3, "reverted": 0, "avg_delta": 14.5},
            }
            chosen = select_next_track_adaptive(tracks, 1, yields, self.grid)
            self.assertEqual(chosen["track_id"], "winning_track")

            units = generate_systemd_units("fox_game", "surface_and_geometry_polisher", ws, "index.html", self.grid, Path(tmp) / "systemd")
            self.assertTrue(Path(units["service"]).exists())
            self.assertTrue(Path(units["timer"]).exists())

    def test_monotonic_keep_and_automatic_git_rollback(self) -> None:
        before = {"score": 56, "composite_quality": 60.0, "checks": {"zero_console_errors": True}, "metrics": {"entropy_bits": 1.0}}
        better = {"score": 89, "composite_quality": 118.0, "checks": {"zero_console_errors": True}, "metrics": {"entropy_bits": 6.5}}
        broken = {"score": 95, "composite_quality": 125.0, "checks": {"zero_console_errors": False}, "metrics": {"entropy_bits": 7.0}}
        self.assertTrue(should_keep_pass(before, better, self.grid)[0])
        self.assertFalse(should_keep_pass(before, broken, self.grid)[0])
        self.assertGreater(compute_composite_quality(better, self.grid), compute_composite_quality(before, self.grid))

        # Run a real 2-pass offline policy_and_code campaign: Pass 1 fixes a magic literal (KEPT), Pass 2 injects a secret (REVERTED!)
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp) / "repo"
            (ws / "src").mkdir(parents=True)
            (ws / "config").mkdir(parents=True)
            (ws / "config" / "g.json").write_text('{"schema_id": "universal.demo.v1", "parameters": {"lim": {"active": 5}}}\n', encoding="utf-8")
            target = ws / "src" / "app.py"
            target.write_text("X = 42\n", encoding="utf-8")

            def mutator(pass_idx: int, _track: dict, tgt: Path, _ev: dict) -> str:
                if pass_idx == 1:
                    tgt.write_text("X = 1\n", encoding="utf-8")
                    return "Removed magic literal"
                tgt.write_text("X = 1\nSECRET = 'ghp_1234567890abcdef1234567890'\n", encoding="utf-8")
                return "Injected accidental secret"

            grid_fast = NodeGrid.from_file(PKG_ROOT / "config" / "continuous_improver_grid.json")
            grid_fast.bounds["pass_cooldown_seconds"] = type(grid_fast.bounds["pass_cooldown_seconds"])("pass_cooldown_seconds", "integer_range", 0, 0, 3600)
            rep = run_improvement_campaign(
                "unit_rollback_test",
                "continuous_code_architect",
                ws,
                "src/app.py",
                grid_fast,
                self.tracks,
                Path(tmp) / "ledger.sqlite",
                max_passes=2,
                executor_mode="mutator",
                custom_mutator=mutator,
            )
            decisions = [p["decision"] for p in rep["passes_this_run"]]
            self.assertEqual(decisions, ["kept", "reverted"])
            # Confirm git rollback restored the clean Pass 1 code!
            self.assertEqual(target.read_text(encoding="utf-8"), "X = 1\n")

    def test_upstream_opencode_patch_checks_cleanly(self) -> None:
        opencode_src = Path("/home/username/teleion-all/sources/opencode-src")
        patch_file = PKG_ROOT / "opencode_fork" / "upstream_agent_ts.patch"
        if opencode_src.exists():
            proc = subprocess.run(
                ["git", "-C", str(opencode_src), "apply", "--check", str(patch_file)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, f"Upstream patch failed --check: {proc.stderr}")


if __name__ == "__main__":
    unittest.main()
