"""Conformance gates (ZeroHardcodedValuesAstGate + DomainAgnosticNamingGate) and unit tests."""
from __future__ import annotations

import ast
import json
import tempfile
import unittest
from pathlib import Path

PKG_ROOT = Path(__file__).resolve().parent.parent
import sys

if str(PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(PKG_ROOT))

from src.durable_queue import DurableJobQueue
from src.evaluator import LocalBitEvaluator, sanitize_categories, sanitize_labels, sanitize_plain_prose
from src.grid_config import NodeGrid, load_targets_grid
from src.http_client import github_blob_to_raw, html_to_plain_text
from src.state_ledger import StateLedger
from src.streams import extract_grounded_fact_sentences, split_camel_symbol


ALLOWED_CANONICAL_NUMBERS = {0, 1, -1, 0.0, 1.0}
FORBIDDEN_DOMAIN_TERMS = {
    "hvac", "plumbing", "real_estate", "realestate", "mortgage", "healthcare",
    "hospitality", "ecommerce", "fintech", "threejs", "babylon", "godot",
    "pixijs", "shopify", "stripe", "cloudflare", "polyhaven", "cisa", "fda",
}


class ZeroHardcodedValuesAstGateTest(unittest.TestCase):
    """Mechanically enforce Rule 01: zero hardcoded behavioral numbers across src/*.py."""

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
    """Mechanically enforce Rule 02: zero industry/brand names in filenames, schemas, or Python symbols."""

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


class PipelineUnitTests(unittest.TestCase):
    def setUp(self) -> None:
        self.grid = NodeGrid.from_file(PKG_ROOT / "config" / "spider_fleet_grid.json")
        self.targets = load_targets_grid(PKG_ROOT / "config" / "spider_targets_grid.json")

    def test_grid_bounds_and_boundary_auto_expansion(self) -> None:
        clamped = self.grid.set_clamped("max_submissions_per_lane_run", 99999)
        self.assertEqual(clamped, int(self.grid.bounds["max_submissions_per_lane_run"].high))
        gen_before = self.grid.generation
        expanded = self.grid.expand_boundary_if_saturated("max_submissions_per_lane_run", float(clamped))
        self.assertTrue(expanded)
        self.assertEqual(self.grid.generation, gen_before + 1)

    def test_html_extraction_and_github_blob_mapping(self) -> None:
        raw_html = "<html><head><title>Pricing</title><script>var secret=999;</script></head><body><p>Starter plan costs $49 per month with 14 day free trial.</p></body></html>"
        plain = html_to_plain_text(raw_html)
        self.assertIn("Starter plan costs $49 per month", plain)
        self.assertNotIn("secret=999", plain)
        raw_url = github_blob_to_raw("https://github.com/org/repo/blob/main/src/app.js")
        self.assertEqual(raw_url, "https://raw.githubusercontent.com/org/repo/main/src/app.js")

    def test_sanitizers_remove_em_dash_underscores_and_markup(self) -> None:
        cleaned = sanitize_plain_prose("Alpha \u2014 beta <slug> https://example.com/x gamma", 120)
        self.assertNotIn("\u2014", cleaned)
        self.assertNotIn("<", cleaned)
        self.assertNotIn("https://", cleaned)
        self.assertEqual(sanitize_categories(["product_and_business", "game-dev"], 3), ["product and business", "game dev"])
        self.assertEqual(len(sanitize_labels(["a", "b", "c", "d", "e"], 3)), 3)
        self.assertEqual(split_camel_symbol("HDRLoaderPass"), "HDRLoader Pass")

    def test_local_evaluator_passes_grounded_and_blocks_pii_or_ungrounded(self) -> None:
        ev = LocalBitEvaluator(self.grid)
        backing = (
            "Acme Field Dispatch Software Pricing Plans. "
            "Starter plan costs $49 per month for 1 user and includes scheduling, dispatch, and invoicing tools. "
            "Growth plan costs $129 per month for 5 users with automated reminders and payment links. "
            "All paid plans include a 14 day free trial and 30 day money back guarantee."
        )
        good_bit = {
            "title": "Acme Field Dispatch Software Pricing Plans",
            "short": "Starter $49 per month, Growth $129 per month, 14 day free trial",
            "text": "Starter plan costs $49 per month for 1 user with scheduling, dispatch, and invoicing tools. Growth plan costs $129 per month for 5 users with automated reminders. Includes 14 day free trial and 30 day guarantee.",
            "link": "https://example.org/pricing",
            "kind": "market",
            "topic": "field-service-software",
            "level": 75,
            "categories": ["business", "tools"],
            "labels": ["pricing", "scheduling"],
        }
        res_ok = ev.evaluate(good_bit, backing)
        self.assertTrue(res_ok.passed, res_ok.reason)

        bad_pii = dict(good_bit)
        bad_pii["text"] = good_bit["text"] + " Contact sales@acme.org for quotes."
        res_pii = ev.evaluate(bad_pii, backing)
        self.assertFalse(res_pii.passed)
        self.assertIn("gate_refused", res_pii.reason)

        bad_numbers = dict(good_bit)
        bad_numbers["text"] = "Starter plan costs $899 per month for 42 users and Growth costs $2499 per month."
        res_num = ev.evaluate(bad_numbers, backing)
        self.assertFalse(res_num.passed)

    def test_state_ledger_wal_delta_and_demand_seeds(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ledger = StateLedger(Path(tmp) / "test.sqlite", self.grid)
            try:
                ledger.upsert_source("https://example.org/a", "stream_01_static_pricing_diff", "example.org", "h1", "e1", 200, 10.0, changed=True)
                self.assertEqual(len(ledger.due_sources_for_audit(100.0, 5)), 1)
                ledger.upsert_demand_seed("seed-1", "wanted", "cloud pricing", 5.0, 4, 0)
                seeds = ledger.top_demand_seeds(5)
                self.assertEqual(seeds[0]["seed_key"], "seed-1")
                sentences = extract_grounded_fact_sentences(
                    "Pro tier costs $49 per month with 14 day free trial. Ignore cookies and privacy policy.",
                    self.grid,
                )
                self.assertTrue(any("$49" in s for s in sentences))
            finally:
                ledger.close()

    def test_all_twentyone_lanes_fiftysix_packs_search_catalog_and_durable_queue(self) -> None:
        lanes = dict(self.targets.get("lanes") or {})
        self.assertEqual(len(lanes), 21)
        packs = sorted((PKG_ROOT / "config" / "target_packs").glob("*.json"))
        self.assertEqual(len(packs), 56)
        cat = json.loads((PKG_ROOT / "config" / "search_engine_catalog_grid.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(int(cat.get("total_engines", 0)), 320)
        self.assertGreaterEqual(len(cat.get("engines") or []), 320)
        self.assertGreaterEqual(len(cat.get("investigation_strategies") or []), 6)
        with tempfile.TemporaryDirectory() as tmp:
            q = DurableJobQueue(Path(tmp) / "q.sqlite", self.grid)
            try:
                self.assertTrue(q.enqueue("job-1", "test_kind", {"v": 1}, priority=2.0))
                self.assertFalse(q.enqueue("job-1", "test_kind", {"v": 1}, priority=2.0))
                claimed = q.claim_next("worker-a")
                self.assertIsNotNone(claimed)
                self.assertEqual(claimed["idempotency_key"], "job-1")
                q.complete(claimed["job_id"], {"ok": True})
                self.assertEqual(q.stats()["done"], 1)
            finally:
                q.close()


if __name__ == "__main__":
    unittest.main()
