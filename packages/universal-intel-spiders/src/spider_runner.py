#!/usr/bin/env python3
"""Universal persistent spider runner CLI.

Executes one or all configured lanes from spider_targets_grid.json with flock safety,
queue backpressure, dual-stage verification, and persistent SQLite WAL receipts.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

PKG_ROOT = Path(__file__).resolve().parent.parent
if str(PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(PKG_ROOT))

from src.dispatcher import IntelDispatcher
from src.evaluator import LocalBitEvaluator
from src.grid_config import NodeGrid, load_targets_grid
from src.http_client import PoliteHttpClient
from src.state_ledger import StateLedger, utc_now_iso
from src.streams import STREAM_HANDLERS


def run_lane(
    lane_id: str,
    grid: NodeGrid,
    targets_cfg: dict[str, Any],
    db_path: Path,
    dry_run: bool = False,
    max_override: int | None = None,
) -> dict[str, Any]:
    """Execute one declared spider lane end-to-end and record receipt in SQLite."""
    lanes = dict(targets_cfg.get("lanes") or {})
    if lane_id not in lanes:
        raise KeyError(f"Unknown lane_id: {lane_id}")
    lane_cfg = dict(lanes[lane_id])
    handler_name = str(lane_cfg.get("handler") or "")
    if handler_name not in STREAM_HANDLERS:
        raise KeyError(f"Unknown stream handler: {handler_name}")

    if max_override is not None:
        grid.set_clamped("max_submissions_per_lane_run", max_override)
        grid.set_clamped("max_enrichments_per_lane_run", max_override)
    if "min_remote_check_score_override" in lane_cfg:
        grid.set_clamped("min_remote_check_score", lane_cfg["min_remote_check_score_override"])

    ledger = StateLedger(db_path, grid)
    started_at = utc_now_iso()
    try:
        ledger.record_grid_event("dispatched", {"lane_id": lane_id, "dry_run": dry_run})
        http = PoliteHttpClient(grid, ledger)
        evaluator = LocalBitEvaluator(grid)
        dispatcher = IntelDispatcher(grid, ledger, dry_run=dry_run)
        dispatcher.ensure_sender_key()

        if not dry_run and handler_name not in (
            "demand_and_freshness_stream",
            "grid_autotuner_stream",
            "ecosystem_integrator_stream",
            "meta_governance_auditor_stream",
            "meta_learning_factory_stream",
            "continuous_release_and_backup_stream",
            "frontier_restore_and_readiness_stream",
            "self_testing_harness_arena_stream",
            "live_search_and_rag_benchmark_stream",
            "persistent_investigator_watchdog_stream",
            "real_case_24industry_bench_stream",
        ):
            cap_ok, cap_info = dispatcher.has_queue_capacity()
            if not cap_ok:
                stats = {
                    "scanned": 0,
                    "changed": 0,
                    "local_passed": 0,
                    "remote_checked": 0,
                    "submitted": 0,
                    "enriched": 0,
                    "artifacts_attached": 0,
                    "skipped_unchanged": 0,
                    "blocked_or_refused": 0,
                    "notes": json.dumps({"paused_backpressure": cap_info}),
                }
                ledger.record_run(lane_id, started_at, stats)
                return {"lane_id": lane_id, "paused": True, "stats": stats}

        handler = STREAM_HANDLERS[handler_name]
        stats = handler(lane_id, lane_cfg, grid, ledger, http, evaluator, dispatcher)
        ledger.record_run(lane_id, started_at, stats)
        ledger.record_grid_event("evaluated", {"lane_id": lane_id, "stats": stats})
        return {"lane_id": lane_id, "paused": False, "stats": stats}
    finally:
        ledger.close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run universal persistent intel spider lanes.")
    parser.add_argument("--lane", default="all", help="Lane ID from spider_targets_grid.json or 'all'.")
    parser.add_argument("--dry-run", action="store_true", help="Evaluate locally and check remotely without submitting.")
    parser.add_argument("--max-items", type=int, default=None, help="Optional clamped max items override for smoke runs.")
    parser.add_argument("--fleet-grid", default=str(PKG_ROOT / "config" / "spider_fleet_grid.json"))
    parser.add_argument("--targets-grid", default=str(PKG_ROOT / "config" / "spider_targets_grid.json"))
    parser.add_argument("--db", default=str(PKG_ROOT / "state" / "spider_fleet.sqlite"))
    args = parser.parse_args(argv)

    grid = NodeGrid.from_file(Path(args.fleet_grid))
    targets_cfg = load_targets_grid(Path(args.targets_grid))
    db_path = Path(args.db)

    lane_ids = list((targets_cfg.get("lanes") or {}).keys()) if args.lane == "all" else [args.lane]
    results = []
    for lid in lane_ids:
        res = run_lane(lid, NodeGrid.from_file(Path(args.fleet_grid)), targets_cfg, db_path, dry_run=args.dry_run, max_override=args.max_items)
        results.append(res)
    print(json.dumps({"ok": True, "dry_run": args.dry_run, "results": results}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
