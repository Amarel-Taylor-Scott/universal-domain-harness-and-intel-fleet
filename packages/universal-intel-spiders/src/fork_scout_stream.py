"""Persistent spider stream discovering custom agent harnesses and active GitHub forks.

Scans open-source harness ecosystems and active diverged forks under permissive SPDX
licenses, links forks to parent repositories via built_on edges, verifies verbatim
against raw README or release pages, submits live Intel bits, and enqueues discoveries
into the durable WAL queue. Zero hardcoded magic numbers and domain-agnostic code.
"""
from __future__ import annotations

import json
import urllib.parse
from pathlib import Path
from typing import Any

from .dispatcher import IntelDispatcher
from .durable_queue import DurableJobQueue
from .evaluator import LocalBitEvaluator, sanitize_plain_prose
from .grid_config import NodeGrid
from .http_client import PoliteHttpClient
from .state_ledger import StateLedger, utc_now_iso


def run_repository_fork_scout_stream(
    lane_id: str,
    lane_cfg: dict[str, Any],
    grid: NodeGrid,
    ledger: StateLedger,
    http: PoliteHttpClient,
    evaluator: LocalBitEvaluator,
    dispatcher: IntelDispatcher,
) -> dict[str, Any]:
    """Discover active open-source agent harnesses and diverged forks, verifying and submitting cleanly."""
    from .streams import _evaluate_and_submit_candidate, _new_stats, ttl_seconds_for_tier

    pkg_root = Path(__file__).resolve().parent.parent
    queue = DurableJobQueue(pkg_root / "state" / "durable_queue.sqlite", grid)
    stats = _new_stats()
    ttl_sec = ttl_seconds_for_tier(grid, str(lane_cfg.get("ttl_tier", "slow")))
    max_subs = grid.get_int("max_submissions_per_lane_run")
    per_q = grid.get_int("max_search_results_per_query")
    allowed_spdx = set(grid.get("allowed_spdx_licences"))
    today = utc_now_iso()[: len("YYYY-MM-DD")]

    forks_enqueued = 0
    parents_checked = 0

    try:
        for raw_q in list(lane_cfg.get("fork_queries") or []):
            if stats["submitted"] >= max_subs:
                break
            q_url = f"https://api.github.com/search/repositories?{urllib.parse.urlencode({'q': str(raw_q), 'sort': 'stars', 'order': 'desc', 'per_page': per_q})}"
            ok, data, _res = http.fetch_json(q_url, use_github_auth=True, respect_robots=False)
            if not ok or not isinstance(data, dict):
                continue

            for repo in list(data.get("items") or []):
                if stats["submitted"] >= max_subs:
                    break
                full_name = str(repo.get("full_name") or "").strip()
                if not full_name or bool(repo.get("archived")):
                    continue
                lic_obj = repo.get("license") or {}
                spdx = str(lic_obj.get("spdx_id") or "") if isinstance(lic_obj, dict) else ""
                if spdx not in allowed_spdx:
                    continue
                parents_checked += 1
                parent_pushed = str(repo.get("pushed_at") or "")
                parent_url = str(repo.get("html_url") or "")

                f_url = f"https://api.github.com/repos/{full_name}/forks?{urllib.parse.urlencode({'sort': 'stargazers', 'per_page': per_q})}"
                f_ok, f_list, _f_res = http.fetch_json(f_url, use_github_auth=True, respect_robots=False)
                if not f_ok or not isinstance(f_list, list):
                    continue

                for fk in f_list:
                    if stats["submitted"] >= max_subs:
                        break
                    fk_name = str(fk.get("full_name") or "").strip()
                    fk_branch = str(fk.get("default_branch") or "main").strip()
                    fk_stars = int(fk.get("stargazers_count", 0) or 0)
                    fk_pushed = str(fk.get("pushed_at") or "")
                    if not fk_name or bool(fk.get("archived")):
                        continue
                    diverged = bool(fk_pushed and parent_pushed and fk_pushed > parent_pushed)
                    if fk_stars == 0 and not diverged:
                        continue

                    q_key = f"active_fork:{fk_name.lower()}"
                    if queue.enqueue(
                        q_key,
                        "integrate_active_fork",
                        {
                            "fork": fk_name,
                            "parent": full_name,
                            "spdx": spdx,
                            "stars": fk_stars,
                            "pushed_at": fk_pushed,
                            "pushed_after_parent": diverged,
                        },
                        priority=float(fk_stars + 1),
                    ):
                        forks_enqueued += 1

                    readme_blob = f"https://github.com/{fk_name}/blob/{fk_branch}/README.md"
                    if ledger.get_source(readme_blob):
                        stats["skipped_unchanged"] += 1
                        continue

                    stats["scanned"] += 1
                    rm_res = http.fetch_url(readme_blob, verify_checker_view=True, respect_robots=False)
                    if not rm_res.ok:
                        stats["blocked_or_refused"] += 1
                        continue

                    excerpt_lines = [
                        sanitize_plain_prose(ln, grid.get_int("max_extract_sentence_chars"))
                        for ln in rm_res.raw_text.splitlines()
                        if len(ln.strip()) >= grid.get_int("min_extract_sentence_chars")
                        and not ln.strip().startswith("!")
                        and not ln.strip().startswith("<")
                    ][: grid.get_int("max_extract_sentences")]
                    if not excerpt_lines:
                        stats["blocked_or_refused"] += 1
                        continue

                    body = f"{fk_name} ({spdx} fork of {full_name}). " + " ".join(excerpt_lines)
                    cand = {
                        "title": f"{fk_name} active {spdx} fork of {full_name}",
                        "short": sanitize_plain_prose(f"{spdx} fork {fk_name} built on {full_name}", grid.get_int("max_short_chars")),
                        "text": body,
                        "link": readme_blob,
                        "kind": "repository",
                        "topic": "agent-harnesses-and-forks",
                        "level": grid.get_int("default_submission_level"),
                        "at": fk_pushed[: len("YYYY-MM-DD")] if len(fk_pushed) >= len("YYYY-MM-DD") else today,
                        "categories": ["development", "tools", "open source"],
                        "labels": ["harness", "fork", spdx.lower(), "open-source"],
                        "asked_as": [
                            f"active open source forks of {full_name}",
                            f"what does the {fk_name} fork add over {full_name}",
                        ],
                        "attributes": {
                            "repository": fk_name,
                            "licence": spdx,
                            "stars": fk_stars,
                            "pushed_at": fk_pushed,
                            "page_checked": today,
                        },
                        "connections": [
                            {"to": parent_url, "kind": "built_on", "why": f"Active GitHub fork of {full_name}."}
                        ],
                    }
                    _evaluate_and_submit_candidate(
                        lane_id, cand, rm_res.plain_text, rm_res.sha256, rm_res.host, ttl_sec,
                        grid, ledger, evaluator, dispatcher, stats,
                    )

        stats["notes"] = json.dumps({
            "parents_checked": parents_checked,
            "forks_enqueued": forks_enqueued,
            "queue_stats": queue.stats(),
        })
        return stats
    finally:
        queue.close()
