"""Persistent Self-Testing Multi-Domain Harness Arena Stream (Stream 19).

Periodically loads declarative positive and adversarial negative-control test fixtures
from config/harness_arena_fixtures_grid.json, runs them live against universal-domain-harness's
registered headless verifier probes, measures exact sensitivity, specificity, accuracy, and
probe latency (ms), and persists state/harness_arena_receipt.json + HARNESS_ARENA_SCOREBOARD.md.

Zero hardcoded magic numeric literals and strictly domain-agnostic symbol names.
"""
from __future__ import annotations

import importlib.util
import json
import shutil
import sys
import time
import types
from pathlib import Path
from typing import Any

from .dispatcher import IntelDispatcher
from .evaluator import LocalBitEvaluator
from .grid_config import NodeGrid
from .http_client import PoliteHttpClient
from .state_ledger import StateLedger, utc_now_iso


def _load_harness_arena_mods(harness_root: Path) -> tuple[Any, dict[str, Any]]:
    alias = "_udh_arena_eval_pkg"
    if alias not in sys.modules:
        pkg = types.ModuleType(alias)
        pkg.__path__ = [str(harness_root / "src")]
        sys.modules[alias] = pkg
        for mod_name in ("grid_kernel", "domain_verification_probes", "frontier_systems_probes", "advanced_systems_probes", "spatiotemporal_5w1h_engine", "verbatim_transcript_engine", "benchmark_runner_engine", "verifiers"):
            spec = importlib.util.spec_from_file_location(
                f"{alias}.{mod_name}",
                harness_root / "src" / f"{mod_name}.py",
            )
            assert spec is not None and spec.loader is not None
            mod = importlib.util.module_from_spec(spec)
            sys.modules[f"{alias}.{mod_name}"] = mod
            spec.loader.exec_module(mod)
    gk = sys.modules[f"{alias}.grid_kernel"]
    ver = sys.modules[f"{alias}.verifiers"]
    h_grid = gk.NodeGrid.from_file(harness_root / "config" / "harness_kernel_grid.json")
    return h_grid, dict(ver.VERIFIER_REGISTRY)


def run_self_testing_harness_arena_stream(
    lane_id: str,
    lane_cfg: dict[str, Any],
    grid: NodeGrid,
    ledger: StateLedger,
    http: PoliteHttpClient,
    evaluator: LocalBitEvaluator,
    dispatcher: IntelDispatcher,
) -> dict[str, Any]:
    """Execute declarative positive + adversarial negative Arena cases against live verifier probes."""
    from .streams import _new_stats

    pkg_root = Path(__file__).resolve().parent.parent
    harness_root = pkg_root.parent / "universal-domain-harness"
    h_grid, verifier_registry = _load_harness_arena_mods(harness_root)
    fixtures_doc = json.loads((pkg_root / "config" / "harness_arena_fixtures_grid.json").read_text(encoding="utf-8"))
    cases = list(fixtures_doc.get("cases") or [])
    stats = _new_stats()

    work_dir = Path("/tmp/teleion_stream19_arena")
    if work_dir.exists():
        shutil.rmtree(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)

    ms_scale = float(h_grid.get_int("ms_per_second"))
    r_digits = h_grid.get_int("metric_round_digits")
    scale_pct = float(h_grid.get_int("analog_scale_max"))

    try:
        pos_total = 0
        pos_ok = 0
        neg_total = 0
        neg_ok = 0
        latencies: list[float] = []
        case_results: list[dict[str, Any]] = []

        for case in cases:
            cid = str(case.get("case_id") or "case")
            probe_name = str(case.get("probe") or "")
            expect_pass = bool(case.get("expect_pass", True))
            fn = str(case.get("filename") or f"{cid}.json")
            c_dir = work_dir / cid
            c_dir.mkdir(parents=True, exist_ok=True)
            f_path = c_dir / fn
            if "raw_text" in case:
                f_path.write_text(str(case["raw_text"]), encoding="utf-8")
            else:
                f_path.write_text(json.dumps(case.get("content") or {}, indent=1), encoding="utf-8")

            stats["scanned"] += 1
            probe_fn = verifier_registry.get(probe_name)
            t0 = time.monotonic()
            if probe_fn is None:
                actual_pass = False
                p_score = 0
            else:
                res = probe_fn(f_path, c_dir / "out", h_grid)
                actual_pass = bool(res.get("passed"))
                p_score = int(res.get("score") or 0)
            dur_ms = (time.monotonic() - t0) * ms_scale
            latencies.append(dur_ms)
            matched = actual_pass == expect_pass

            if expect_pass:
                pos_total += 1
                if matched:
                    pos_ok += 1
            else:
                neg_total += 1
                if matched:
                    neg_ok += 1

            if matched:
                stats["local_passed"] += 1
            else:
                stats["blocked_or_refused"] += 1

            case_results.append(
                {
                    "case_id": cid,
                    "probe": probe_name,
                    "expect_pass": expect_pass,
                    "actual_pass": actual_pass,
                    "matched": matched,
                    "probe_score": p_score,
                    "latency_ms": round(dur_ms, r_digits),
                }
            )

        total_n = pos_total + neg_total
        matched_n = pos_ok + neg_ok
        sensitivity = (float(pos_ok) / float(max(1, pos_total))) * scale_pct
        specificity = (float(neg_ok) / float(max(1, neg_total))) * scale_pct
        accuracy = (float(matched_n) / float(max(1, total_n))) * scale_pct
        max_lat = max(latencies) if latencies else 0.0
        mean_lat = (sum(latencies) / float(len(latencies))) if latencies else 0.0
        all_matched = total_n > 0 and matched_n == total_n

        receipt = {
            "schema_id": "universal.harness_arena_receipt.v1",
            "generated_at": utc_now_iso(),
            "lane_id": lane_id,
            "provenance_tag": "recorded",
            "all_matched": all_matched,
            "total_cases": total_n,
            "positive_passed": pos_ok,
            "positive_total": pos_total,
            "negative_caught": neg_ok,
            "negative_total": neg_total,
            "sensitivity_pct": round(sensitivity, r_digits),
            "specificity_pct": round(specificity, r_digits),
            "accuracy_pct": round(accuracy, r_digits),
            "mean_latency_ms": round(mean_lat, r_digits),
            "max_latency_ms": round(max_lat, r_digits),
            "cases": case_results,
        }
        receipt_path = pkg_root / "state" / "harness_arena_receipt.json"
        receipt_path.write_text(json.dumps(receipt, indent=1) + "\n", encoding="utf-8")

        md_lines = [
            "# Self-Testing Multi-Domain Harness Arena Scoreboard",
            "",
            f"- Generated: `{receipt['generated_at']}`",
            f"- Overall Verdict: `{'PASS' if all_matched else 'REGRESSION'}` (`{matched_n}/{total_n}` matched)",
            f"- Sensitivity (True Positives): `{receipt['sensitivity_pct']}%` (`{pos_ok}/{pos_total}`)",
            f"- Specificity (Adversarial Negatives Caught): `{receipt['specificity_pct']}%` (`{neg_ok}/{neg_total}`)",
            f"- Latency: mean `{receipt['mean_latency_ms']} ms`, max `{receipt['max_latency_ms']} ms`",
            "",
            "| Case ID | Probe | Expected | Actual | Match | Score | Latency (ms) |",
            "|---|---|---|---|---|---|---|",
        ]
        for cr in case_results:
            md_lines.append(
                f"| `{cr['case_id']}` | `{cr['probe']}` | `{cr['expect_pass']}` | `{cr['actual_pass']}` | `{cr['matched']}` | `{cr['probe_score']}` | `{cr['latency_ms']}` |"
            )
        md_path = pkg_root / "state" / "HARNESS_ARENA_SCOREBOARD.md"
        md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

        stats["notes"] = json.dumps(
            {
                "all_matched": all_matched,
                "matched": f"{matched_n}/{total_n}",
                "sensitivity_pct": receipt["sensitivity_pct"],
                "specificity_pct": receipt["specificity_pct"],
                "receipt": str(receipt_path),
            }
        )
        return stats
    finally:
        if work_dir.exists():
            shutil.rmtree(work_dir, ignore_errors=True)
