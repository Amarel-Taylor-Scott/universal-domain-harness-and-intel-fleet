"""Closed-loop autonomous grid auto-tuner and swarm self-adjustment governor.

Evaluates live /mine.json acceptance ratios, queue room, host cooldown health, and
demand spikes to adjust spider_fleet_grid.json parameters strictly within ParameterBounds
with full GridLedger audit trails and dynamic boundary expansion.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .dispatcher import IntelDispatcher
from .evaluator import LocalBitEvaluator
from .grid_config import NodeGrid
from .http_client import PoliteHttpClient
from .state_ledger import StateLedger, utc_now_iso


def run_grid_autotuner_stream(
    lane_id: str,
    lane_cfg: dict[str, Any],
    grid: NodeGrid,
    ledger: StateLedger,
    http: PoliteHttpClient,
    evaluator: LocalBitEvaluator,
    dispatcher: IntelDispatcher,
) -> dict[str, Any]:
    """Adjust operational settings dynamically based on verified live checker feedback."""
    from .streams import _new_stats

    stats = _new_stats()
    pkg_root = Path(__file__).resolve().parent.parent
    grid_path = grid.source_path or (pkg_root / "config" / "spider_fleet_grid.json")

    mine = dispatcher.fetch_mine()
    sync_counts = ledger.sync_remote_states(list(mine.get("bits") or []))
    shown = int(sync_counts.get("shown", 0))
    refused = int(sync_counts.get("refused", 0))
    checked_total = shown + refused
    queue_room = int(mine.get("queue_room", 0) or 0)
    pass_rate = float(shown) / float(checked_total) if checked_total > 0 else 1.0
    stats["scanned"] = checked_total

    adjustments: list[dict[str, Any]] = []
    min_sample = grid.get_int("autotuner_min_checked_sample")
    expand_floor = grid.get_float("autotuner_expand_pass_rate")
    tighten_ceiling = grid.get_float("autotuner_tighten_pass_rate")
    step_delta = grid.get_int("autotuner_step_delta")
    word_step = grid.get_float("autotuner_word_share_step")

    raw_grid = json.loads(grid_path.read_text(encoding="utf-8"))
    modified = False

    if checked_total >= min_sample:
        cur_max = grid.get_int("max_submissions_per_lane_run")
        cur_word = grid.get_float("min_local_word_share")
        if pass_rate >= expand_floor and queue_room >= grid.get_int("min_queue_room_before_submit"):
            target = cur_max + step_delta
            expanded = grid.expand_boundary_if_saturated("max_submissions_per_lane_run", float(target))
            new_val = grid.set_clamped("max_submissions_per_lane_run", target)
            if new_val != cur_max or expanded:
                raw_grid["parameters"]["max_submissions_per_lane_run"]["active"] = new_val
                raw_grid["parameters"]["max_submissions_per_lane_run"]["high"] = grid.bounds["max_submissions_per_lane_run"].high
                raw_grid["generation"] = grid.generation
                modified = True
                adjustments.append({
                    "parameter": "max_submissions_per_lane_run",
                    "was": cur_max,
                    "now": new_val,
                    "boundary_expanded": expanded,
                    "reason": "high_live_acceptance_and_queue_headroom",
                })
        elif pass_rate < tighten_ceiling:
            new_max = grid.set_clamped("max_submissions_per_lane_run", cur_max - step_delta)
            new_word = grid.set_clamped("min_local_word_share", cur_word + word_step)
            if new_max != cur_max or new_word != cur_word:
                raw_grid["parameters"]["max_submissions_per_lane_run"]["active"] = new_max
                raw_grid["parameters"]["min_local_word_share"]["active"] = new_word
                modified = True
                adjustments.append({
                    "parameter": "max_submissions_per_lane_run_and_word_share",
                    "was": {"max_sub": cur_max, "word_share": cur_word},
                    "now": {"max_sub": new_max, "word_share": new_word},
                    "reason": "tightened_after_live_refusals",
                })

    if modified:
        grid_path.write_text(json.dumps(raw_grid, indent=1) + "\n", encoding="utf-8")
        ledger.record_grid_event("promoted", {"adjustments": adjustments, "pass_rate": pass_rate})
        stats["changed"] = len(adjustments)
    else:
        ledger.record_grid_event("verified", {"adjustments": [], "pass_rate": pass_rate, "checked_total": checked_total})

    report = {
        "updated_at": utc_now_iso(),
        "handle": mine.get("handle", ""),
        "queue_room": queue_room,
        "live_shown": shown,
        "live_refused": refused,
        "live_pass_rate": pass_rate,
        "adjustments": adjustments,
        "active_grid_generation": raw_grid.get("generation", 1),
    }
    report_path = pkg_root / "state" / "AUTOTUNER_REPORT.json"
    report_path.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    stats["notes"] = json.dumps(report)
    return stats
