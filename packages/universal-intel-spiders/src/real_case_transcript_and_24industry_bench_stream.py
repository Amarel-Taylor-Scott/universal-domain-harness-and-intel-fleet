"""Persistent Real-Case 24-Industry Benchmark & Verbatim Causal Scorecard Stream (Stream 22).

Periodically executes the full 96-task, 24-industry real-case benchmark suite against live
universal-domain-harness verifier probes, runs Probe #32 independent metric recomputation
(Sensitivity, Specificity, Brier Score, Expected Calibration Error, Abstention Precision),
and writes state/real_case_24industry_receipt.json + state/REAL_CASE_24INDUSTRY_SCORECARD.md.

Zero hardcoded magic numeric literals and strictly domain-agnostic symbol names.
"""
from __future__ import annotations

import importlib.util
import json
import shutil
import sys
import types
from pathlib import Path
from typing import Any

from .dispatcher import IntelDispatcher
from .evaluator import LocalBitEvaluator
from .grid_config import NodeGrid
from .http_client import PoliteHttpClient
from .state_ledger import StateLedger, utc_now_iso


def _load_harness_bench_mods(harness_root: Path) -> tuple[Any, Any, Any]:
    alias = "_udh_bench24_pkg"
    if alias not in sys.modules:
        pkg = types.ModuleType(alias)
        pkg.__path__ = [str(harness_root / "src")]
        sys.modules[alias] = pkg
        for mod_name in (
            "grid_kernel",
            "domain_verification_probes",
            "frontier_systems_probes",
            "advanced_systems_probes",
            "spatiotemporal_5w1h_engine",
            "verbatim_transcript_engine",
            "benchmark_runner_engine",
            "verifiers",
        ):
            spec = importlib.util.spec_from_file_location(
                f"{alias}.{mod_name}",
                harness_root / "src" / f"{mod_name}.py",
            )
            assert spec is not None and spec.loader is not None
            mod = importlib.util.module_from_spec(spec)
            sys.modules[f"{alias}.{mod_name}"] = mod
            spec.loader.exec_module(mod)
    gk = sys.modules[f"{alias}.grid_kernel"]
    bre = sys.modules[f"{alias}.benchmark_runner_engine"]
    ver = sys.modules[f"{alias}.verifiers"]
    h_grid = gk.NodeGrid.from_file(harness_root / "config" / "harness_kernel_grid.json")
    return h_grid, bre, dict(ver.VERIFIER_REGISTRY)


def run_real_case_24industry_bench_stream(
    lane_id: str,
    lane_cfg: dict[str, Any],
    grid: NodeGrid,
    ledger: StateLedger,
    http: PoliteHttpClient,
    evaluator: LocalBitEvaluator,
    dispatcher: IntelDispatcher,
) -> dict[str, Any]:
    """Execute the live 96-task 24-industry real-case benchmark suite and verify Probe #32 calibration."""
    from .streams import _new_stats

    pkg_root = Path(__file__).resolve().parent.parent
    harness_root = pkg_root.parent / "universal-domain-harness"
    h_grid, bre, verifier_registry = _load_harness_bench_mods(harness_root)
    corpus_cfg = json.loads((harness_root / "config" / "real_case_corpus_grid.json").read_text(encoding="utf-8"))
    stats = _new_stats()

    work_dir = Path("/tmp/teleion_stream22_bench24")
    if work_dir.exists():
        shutil.rmtree(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)

    try:
        exec_res = bre.execute_multi_industry_benchmark_suite(
            corpus_cfg,
            work_dir,
            h_grid,
            verifier_registry=verifier_registry,
        )
        sc_json = Path(exec_res["scorecard_json_path"])
        sc_md = Path(exec_res["scorecard_md_path"])
        probe_res = bre.run_benchmark_execution_scorecard_probe(sc_json, work_dir / "audit", h_grid)

        metrics = dict(exec_res.get("overall_metrics") or {})
        stats["scanned"] = int(metrics.get("total_evaluated") or 0)
        stats["local_passed"] = int(metrics.get("true_positives") or 0) + int(metrics.get("true_negatives") or 0)
        if not probe_res.get("passed"):
            stats["blocked_or_refused"] += 1

        # Persist clean summary receipt + markdown scorecard in spiders state/ and harness generated_artifacts/
        out_art_dir = harness_root / "generated_artifacts" / "real_case_benchmarks"
        out_art_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(sc_json, out_art_dir / "REAL_CASE_24INDUSTRY_SCORECARD.json")
        shutil.copy2(sc_md, out_art_dir / "REAL_CASE_24INDUSTRY_SCORECARD.md")
        shutil.copy2(Path(exec_res["manifest_path"]), out_art_dir / "multi_industry_5w1h_benchmark_manifest.json")
        tasks_jsonl = Path(exec_res["manifest_path"]).parent / "multi_industry_5w1h_tasks.jsonl"
        if tasks_jsonl.exists():
            shutil.copy2(tasks_jsonl, out_art_dir / "multi_industry_5w1h_tasks.jsonl")

        state_md = pkg_root / "state" / "REAL_CASE_24INDUSTRY_SCORECARD.md"
        shutil.copy2(sc_md, state_md)

        receipt = {
            "schema_id": "universal.real_case_24industry_receipt.v1",
            "lane_id": lane_id,
            "evaluated_at": utc_now_iso(),
            "provenance_tag": "benchmark",
            "industries_covered": int(exec_res.get("industries_covered") or 0),
            "total_tasks": int(exec_res.get("total_tasks") or 0),
            "probe_32_passed": bool(probe_res.get("passed")),
            "probe_32_score": int(probe_res.get("score") or 0),
            "overall_metrics": metrics,
            "scorecard_md": str(state_md),
        }
        receipt_path = pkg_root / "state" / "real_case_24industry_receipt.json"
        receipt_path.write_text(json.dumps(receipt, indent=1) + "\n", encoding="utf-8")

        stats["notes"] = json.dumps(
            {
                "passed": receipt["probe_32_passed"],
                "industries": receipt["industries_covered"],
                "tasks": receipt["total_tasks"],
                "sensitivity": metrics.get("sensitivity"),
                "specificity": metrics.get("specificity"),
                "brier": metrics.get("brier_score"),
                "ece": metrics.get("ece_score"),
                "receipt": str(receipt_path),
            }
        )
        return stats
    finally:
        if work_dir.exists():
            shutil.rmtree(work_dir)
