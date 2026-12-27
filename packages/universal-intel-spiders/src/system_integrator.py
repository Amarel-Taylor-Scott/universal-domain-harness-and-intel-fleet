"""Autonomous ecosystem integrator discovering new public tools, projects, and ideas.

Continuously scans emerging SPDX-licensed repositories, public APIs, and configured
local workspace directories, enqueues integration jobs into the durable WAL queue,
writes structured non-destructive adapter proposals, and updates integration telemetry.
Zero hardcoded magic numbers and strictly domain-agnostic symbol names.
"""
from __future__ import annotations

import datetime as dt
import json
import urllib.parse
from pathlib import Path
from typing import Any

from .dispatcher import IntelDispatcher
from .durable_queue import DurableJobQueue
from .evaluator import LocalBitEvaluator, sanitize_plain_prose
from .grid_config import NodeGrid
from .http_client import PoliteHttpClient, sha256_text
from .state_ledger import StateLedger, utc_now_iso


def run_ecosystem_integrator_stream(
    lane_id: str,
    lane_cfg: dict[str, Any],
    grid: NodeGrid,
    ledger: StateLedger,
    http: PoliteHttpClient,
    evaluator: LocalBitEvaluator,
    dispatcher: IntelDispatcher,
) -> dict[str, Any]:
    """Discover new external systems and local projects/ideas and queue integration proposals."""
    from .streams import _new_stats

    pkg_root = Path(__file__).resolve().parent.parent
    proposals_dir = pkg_root / "state" / "integration_proposals"
    proposals_dir.mkdir(parents=True, exist_ok=True)
    queue = DurableJobQueue(pkg_root / "state" / "durable_queue.sqlite", grid)
    stats = _new_stats()

    max_props = grid.get_int("integrator_max_proposals_per_run")
    lookback_days = grid.get_int("integrator_lookback_days")
    cutoff = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=lookback_days)).strftime("%Y-%m-%d")
    allowed_spdx = set(grid.get("allowed_spdx_licences"))
    per_q = grid.get_int("max_search_results_per_query")

    new_external = 0
    new_local = 0
    processed_jobs = 0

    try:
        # 1. Discover newly pushed public SPDX repositories matching configured ecosystem queries
        for raw_q in list(lane_cfg.get("discovery_queries") or []):
            if new_external >= max_props:
                break
            q_full = f"{raw_q} pushed:>={cutoff}"
            url = f"https://api.github.com/search/repositories?{urllib.parse.urlencode({'q': q_full, 'sort': 'updated', 'per_page': per_q})}"
            ok, data, _res = http.fetch_json(url, use_github_auth=True, respect_robots=False)
            if not ok or not isinstance(data, dict):
                continue
            for item in list(data.get("items") or []):
                if new_external >= max_props:
                    break
                full_name = str(item.get("full_name") or "").strip()
                html_url = str(item.get("html_url") or "").strip()
                lic_obj = item.get("license") or {}
                spdx = str(lic_obj.get("spdx_id") or "") if isinstance(lic_obj, dict) else ""
                if not full_name or spdx not in allowed_spdx:
                    continue
                stats["scanned"] += 1
                key = f"ext_repo:{full_name.lower()}"
                payload = {
                    "origin": "public_ecosystem",
                    "name": full_name,
                    "url": html_url,
                    "licence": spdx,
                    "stars": int(item.get("stargazers_count", 0) or 0),
                    "language": str(item.get("language") or ""),
                    "description": sanitize_plain_prose(str(item.get("description") or ""), grid.get_int("max_short_chars")),
                    "pushed_at": str(item.get("pushed_at") or ""),
                }
                if queue.enqueue(key, "integrate_public_system", payload, priority=float(payload["stars"] + 1)):
                    new_external += 1

        # 2. Discover local packages and newly written idea documents (never modifies source files)
        for watch_str in list(lane_cfg.get("local_watch_dirs") or []):
            watch_dir = Path(watch_str)
            if not watch_dir.exists():
                continue
            for child in sorted(watch_dir.iterdir()):
                if new_local >= max_props:
                    break
                if child.name.startswith(".") or child.name == "__pycache__":
                    continue
                stats["scanned"] += 1
                key = f"local_asset:{child.resolve()}"
                payload = {
                    "origin": "local_workspace",
                    "name": child.name,
                    "path": str(child.resolve()),
                    "is_dir": child.is_dir(),
                    "discovered_at": utc_now_iso(),
                }
                if queue.enqueue(key, "integrate_local_project", payload, priority=1.0):
                    new_local += 1

        # 3. Drain a bounded batch from the durable queue into structured integration proposals
        claim_limit = grid.get_int("queue_claim_batch_size")
        for _ in range(claim_limit):
            job = queue.claim_next(worker_id=lane_id)
            if not job:
                break
            payload = dict(job.get("payload") or {})
            slug = sha256_text(str(job["idempotency_key"]))[: grid.get_int("hash_prefix_chars")]
            proposal = {
                "schema_id": "universal.integration_proposal.v1",
                "proposal_id": f"prop-{slug}",
                "job_kind": job["job_kind"],
                "created_at": utc_now_iso(),
                "candidate": payload,
                "recommended_action": (
                    "add_to_target_pack_or_harness_profile"
                    if job["job_kind"] == "integrate_public_system"
                    else "wire_declarative_harness_profile_or_variation"
                ),
                "status": "proposed",
            }
            out_file = proposals_dir / f"prop-{slug}.json"
            out_file.write_text(json.dumps(proposal, indent=1) + "\n", encoding="utf-8")
            queue.complete(int(job["job_id"]), {"proposal_file": str(out_file)})
            processed_jobs += 1
            stats["changed"] += 1

        q_stats = queue.stats()
        stats["notes"] = json.dumps({
            "new_external_enqueued": new_external,
            "new_local_enqueued": new_local,
            "proposals_written": processed_jobs,
            "queue_stats": q_stats,
        })
        return stats
    finally:
        queue.close()
