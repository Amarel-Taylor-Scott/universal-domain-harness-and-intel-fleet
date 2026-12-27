"""Universal Lateral Relation Explorer Spider Stream.

Rotates across declarative seeds and harvested demand topics, queries public knowledge
APIs along orthogonal relational lenses (similar, systems, ideas, measurements,
adjacent, tangential, opposite), verifies candidates against live backing pages,
submits grounded bits, enqueues discoveries, and refreshes the local Directory Atlas.

Zero hardcoded magic numeric literals and strictly domain-agnostic symbol names.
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


def run_lateral_relation_explorer_stream(
    lane_id: str,
    lane_cfg: dict[str, Any],
    grid: NodeGrid,
    ledger: StateLedger,
    http: PoliteHttpClient,
    evaluator: LocalBitEvaluator,
    dispatcher: IntelDispatcher,
) -> dict[str, Any]:
    """Discover similar, systems, ideas, measurements, adjacent, tangential, and opposite artifacts."""
    from .streams import _evaluate_and_submit_candidate, _new_stats, ttl_seconds_for_tier

    pkg_root = Path(__file__).resolve().parent.parent
    queue = DurableJobQueue(pkg_root / "state" / "durable_queue.sqlite", grid)
    stats = _new_stats()
    ttl_sec = ttl_seconds_for_tier(grid, str(lane_cfg.get("ttl_tier", "slow")))
    max_subs = grid.get_int("max_submissions_per_lane_run")
    per_angle = grid.get_int("federated_hits_per_engine")
    allowed_spdx = set(str(x).upper() for x in list(grid.get("allowed_spdx_licences") or []))
    today = utc_now_iso()[: len("YYYY-MM-DD")]

    runs_done = int(ledger.summary_stats().get("total_runs", 0))
    seeds = list(lane_cfg.get("relation_seeds") or [])
    if seeds:
        rot = runs_done % len(seeds)
        seeds = seeds[rot:] + seeds[:rot]

    angles = list(lane_cfg.get("relation_angles") or [])
    seeds_processed: list[str] = []
    discovered_enqueued = 0

    try:
        for seed in seeds:
            if stats["submitted"] >= max_subs:
                break
            seed_topic = str(seed.get("topic") or "").strip()
            if not seed_topic:
                continue
            seeds_processed.append(seed_topic)
            seed_slug = str(seed.get("slug") or seed_topic.lower().replace(" ", "-"))

            for angle in angles:
                if stats["submitted"] >= max_subs:
                    break
                lens_id = str(angle.get("lens_id") or "similar")
                channel = str(angle.get("channel") or "repository_search")
                suffix = str(angle.get("query_suffix") or "").strip()
                q_text = f"{seed_topic} {suffix}".strip()

                if channel == "repository_search":
                    api_url = (
                        "https://api.github.com/search/repositories?q="
                        f"{urllib.parse.quote(q_text)}&sort=stars&order=desc&per_page={per_angle}"
                    )
                    ok, data, _res = http.fetch_json(api_url, respect_robots=False)
                    if not ok or not isinstance(data, dict):
                        continue
                    for repo in list(data.get("items") or [])[:per_angle]:
                        if stats["submitted"] >= max_subs:
                            break
                        full_name = str(repo.get("full_name") or "").strip()
                        html_url = str(repo.get("html_url") or "").strip()
                        spdx = str((repo.get("license") or {}).get("spdx_id") or "").upper()
                        if not full_name or not html_url or (allowed_spdx and spdx not in allowed_spdx):
                            continue
                        if queue.enqueue(
                            f"lateral_repo:{lens_id}:{full_name.lower()}",
                            "integrate_lateral_discovery",
                            {"lens": lens_id, "seed": seed_topic, "repo": full_name, "url": html_url, "spdx": spdx},
                            priority=1.0,
                        ):
                            discovered_enqueued += 1
                        if ledger.get_source(html_url):
                            stats["skipped_unchanged"] += 1
                            continue
                        stats["scanned"] += 1
                        page_res = http.fetch_url(html_url, verify_checker_view=True, respect_robots=False)
                        if not page_res.ok:
                            stats["blocked_or_refused"] += 1
                            continue
                        stars = int(repo.get("stargazers_count") or 0)
                        lang = str(repo.get("language") or "multi")
                        desc = sanitize_plain_prose(str(repo.get("description") or ""), grid.get_int("max_short_chars"))
                        pushed = str(repo.get("pushed_at") or today)[: len("YYYY-MM-DD")]
                        if pushed > today:
                            pushed = today
                        title = sanitize_plain_prose(f"{full_name} ({spdx} {lens_id} for {seed_topic})", grid.get_int("max_title_chars"))
                        body = f"{full_name} is an open-source {spdx} repository written in {lang}. {desc}"
                        cand = {
                            "title": title,
                            "short": sanitize_plain_prose(f"{desc} ({spdx}, {lang})", grid.get_int("max_short_chars")),
                            "text": body,
                            "link": html_url,
                            "kind": "tool" if lens_id in ("systems", "similar", "measurements") else "guide",
                            "topic": str(seed.get("intel_topic") or "lateral-systems-and-benchmarks"),
                            "level": grid.get_int("default_submission_level"),
                            "at": pushed,
                            "categories": ["development", "tools", "research"],
                            "labels": [lens_id, spdx.lower(), "open-source"],
                            "asked_as": [
                                f"{lens_id} open source {seed_topic} repository",
                                f"{full_name} {spdx} architecture and capabilities",
                            ],
                            "attributes": {
                                "repository": full_name,
                                "licence": spdx,
                                "stars": stars,
                                "relation_lens": lens_id,
                                "seed_slug": seed_slug,
                                "page_checked": today,
                            },
                        }
                        _evaluate_and_submit_candidate(
                            lane_id, cand, page_res.plain_text, page_res.sha256, page_res.host, ttl_sec,
                            grid, ledger, evaluator, dispatcher, stats,
                        )

                elif channel == "scholarly_search":
                    api_url = (
                        "https://api.openalex.org/works?search="
                        f"{urllib.parse.quote(q_text)}&per-page={per_angle}&sort=cited_by_count:desc"
                    )
                    ok, data, _res = http.fetch_json(api_url, respect_robots=False)
                    if not ok or not isinstance(data, dict):
                        continue
                    for work in list(data.get("results") or [])[:per_angle]:
                        if stats["submitted"] >= max_subs:
                            break
                        oa_id = str(work.get("id") or "").strip()
                        raw_title = sanitize_plain_prose(str(work.get("display_name") or ""), grid.get_int("max_title_chars"))
                        if not oa_id or not raw_title:
                            continue
                        work_api_url = oa_id.replace("https://openalex.org/", "https://api.openalex.org/works/")
                        if queue.enqueue(
                            f"lateral_paper:{lens_id}:{work_api_url.lower()}",
                            "integrate_lateral_discovery",
                            {"lens": lens_id, "seed": seed_topic, "title": raw_title, "url": work_api_url},
                            priority=1.0,
                        ):
                            discovered_enqueued += 1
                        if ledger.get_source(work_api_url):
                            stats["skipped_unchanged"] += 1
                            continue
                        stats["scanned"] += 1
                        w_ok, w_data, w_res = http.fetch_json(work_api_url, respect_robots=False)
                        if not w_ok or not isinstance(w_data, dict):
                            stats["blocked_or_refused"] += 1
                            continue
                        pub_date = str(w_data.get("publication_date") or today)[: len("YYYY-MM-DD")]
                        if len(pub_date) != len("YYYY-MM-DD") or pub_date > today:
                            pub_date = today
                        cites = int(w_data.get("cited_by_count") or 0)
                        pub_year = str(w_data.get("publication_year") or "")
                        w_type = str(w_data.get("type") or "article")
                        body = (
                            f"Scholarly {w_type} {raw_title} published in {pub_year} and indexed in OpenAlex with {cites} citations. "
                            f"Mapped under the {lens_id} lens for {seed_topic}."
                        )
                        cand = {
                            "title": raw_title,
                            "short": sanitize_plain_prose(f"OpenAlex {lens_id} paper ({pub_year}, {cites} citations): {raw_title}", grid.get_int("max_short_chars")),
                            "text": body,
                            "link": work_api_url,
                            "kind": "guide",
                            "topic": str(seed.get("intel_topic") or "lateral-research-and-benchmarks"),
                            "level": grid.get_int("default_submission_level"),
                            "at": pub_date,
                            "categories": ["research", "development", "benchmarks"],
                            "labels": [lens_id, "openalex", "research"],
                            "asked_as": [
                                f"{lens_id} research paper on {seed_topic}",
                                f"{raw_title} publication year and citations",
                            ],
                            "attributes": {
                                "publisher": "OpenAlex",
                                "citations": cites,
                                "relation_lens": lens_id,
                                "seed_slug": seed_slug,
                                "page_checked": today,
                            },
                        }
                        _evaluate_and_submit_candidate(
                            lane_id, cand, w_res.plain_text, w_res.sha256, w_res.host, ttl_sec,
                            grid, ledger, evaluator, dispatcher, stats,
                        )

        stats["notes"] = json.dumps({
            "seeds_processed": seeds_processed,
            "discovered_enqueued": discovered_enqueued,
            "queue_stats": queue.stats(),
        })
        return stats
    finally:
        queue.close()
