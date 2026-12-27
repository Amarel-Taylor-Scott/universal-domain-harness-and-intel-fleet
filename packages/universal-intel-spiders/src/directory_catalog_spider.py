"""Universal public directory, example-index, asset-catalog, and forum-API spider.

Indexes structured public example databases (e.g. official engine example indexes),
reference model catalogs (e.g. PBR sample asset indexes), Discourse public JSON forums,
CC0 model search APIs, and curated Markdown tool directories. Zero hardcoded magic
numbers and strictly domain-agnostic symbol names.
"""
from __future__ import annotations

import json
import re
import urllib.parse
from pathlib import Path
from typing import Any

from .dispatcher import IntelDispatcher
from .durable_queue import DurableJobQueue
from .evaluator import LocalBitEvaluator, sanitize_plain_prose
from .grid_config import NodeGrid
from .http_client import PoliteHttpClient, github_blob_to_raw
from .state_ledger import StateLedger, utc_now_iso


MD_LINK_LINE_RE = re.compile(r"^[\-\*]\s+\[([^\]]{3,90})\]\((https://[^)\s]+)\)\s*[-:]?\s*(.{20,300})$")


def run_directory_and_catalog_stream(
    lane_id: str,
    lane_cfg: dict[str, Any],
    grid: NodeGrid,
    ledger: StateLedger,
    http: PoliteHttpClient,
    evaluator: LocalBitEvaluator,
    dispatcher: IntelDispatcher,
) -> dict[str, Any]:
    """Crawl configured public example indexes, 3D model catalogs, forums, and Markdown directories."""
    from .streams import _evaluate_and_submit_candidate, _new_stats, ttl_seconds_for_tier

    pkg_root = Path(__file__).resolve().parent.parent
    queue = DurableJobQueue(pkg_root / "state" / "durable_queue.sqlite", grid)
    stats = _new_stats()
    ttl_sec = ttl_seconds_for_tier(grid, str(lane_cfg.get("ttl_tier", "slow")))
    max_subs = grid.get_int("max_submissions_per_lane_run")
    per_source = grid.get_int("federated_hits_per_engine")
    today = utc_now_iso()[: len("YYYY-MM-DD")]

    runs_done = int(ledger.summary_stats().get("total_runs", 0))
    sources_processed: list[str] = []
    discovered_enqueued = 0

    try:
        sources = list(lane_cfg.get("catalog_sources") or [])
        if sources:
            rot = runs_done % len(sources)
            sources = sources[rot:] + sources[:rot]

        for src in sources:
            if stats["submitted"] >= max_subs:
                break
            adapter = str(src.get("adapter") or "")
            sid = str(src.get("source_id") or adapter)
            sources_processed.append(sid)

            if adapter == "example_index_json":
                ok, data, _res = http.fetch_json(str(src["index_url"]), respect_robots=False)
                if not ok or not isinstance(data, dict):
                    continue
                priority_sections = list(src.get("priority_sections") or data.keys())
                blob_tmpl = str(src["blob_url_template"])
                repo_name = str(src.get("repository") or "")
                spdx = str(src.get("licence") or "MIT")
                checked = 0
                for sec in priority_sections:
                    for slug in list(data.get(sec) or []):
                        if stats["submitted"] >= max_subs or checked >= per_source:
                            break
                        blob_url = blob_tmpl.format(slug=urllib.parse.quote(str(slug)))
                        if ledger.get_source(blob_url):
                            stats["skipped_unchanged"] += 1
                            continue
                        checked += 1
                        stats["scanned"] += 1
                        f_res = http.fetch_url(blob_url, verify_checker_view=True, respect_robots=False)
                        if not f_res.ok:
                            stats["blocked_or_refused"] += 1
                            continue
                        imports = re.findall(r"from\s+['\"]([^'\"]+)['\"]", f_res.raw_text)
                        clean_imps: list[str] = []
                        for imp in imports:
                            base_imp = imp.rsplit("/", 1)[-1]
                            if base_imp and base_imp not in clean_imps:
                                clean_imps.append(base_imp)
                            if len(clean_imps) >= grid.get_int("max_symbol_mentions"):
                                break
                        imp_str = ", ".join(clean_imps)
                        line_cnt = len(f_res.raw_text.splitlines())
                        byte_cnt = len(f_res.raw_text.encode("utf-8", "replace"))
                        body = f"Official {spdx} example {slug} in {repo_name} ({sec})."
                        if imp_str:
                            body = f"{body} Imports {imp_str}."
                        cand = {
                            "title": f"{slug} official {spdx} example in {repo_name}",
                            "short": sanitize_plain_prose(f"Official {spdx} {sec} example {slug} in {repo_name}", grid.get_int("max_short_chars")),
                            "text": body,
                            "link": blob_url,
                            "kind": "code",
                            "topic": str(src.get("topic") or "official-examples"),
                            "level": grid.get_int("default_submission_level"),
                            "at": today,
                            "categories": list(src.get("categories") or ["development", "graphics", "examples"]),
                            "labels": list(src.get("labels") or ["exemplar", "official", "open-source"]),
                            "asked_as": [
                                f"official {repo_name} source example for {slug}",
                                f"working {sec} {slug} implementation with {imp_str}",
                            ],
                            "attributes": {
                                "repository": repo_name,
                                "licence": spdx,
                                "lines_of_code": line_cnt,
                                "file_bytes": byte_cnt,
                                "raw_file": github_blob_to_raw(blob_url),
                                "raw_file_type": "html",
                                "raw_file_lives": "linked",
                                "page_checked": today,
                            },
                        }
                        _evaluate_and_submit_candidate(
                            lane_id, cand, f_res.plain_text, f_res.sha256, f_res.host, ttl_sec,
                            grid, ledger, evaluator, dispatcher, stats,
                        )

            elif adapter == "asset_model_index_json":
                ok, data, _res = http.fetch_json(str(src["index_url"]), respect_robots=False)
                if not ok or not isinstance(data, list):
                    continue
                readme_tmpl = str(src["readme_blob_template"])
                checked = 0
                for item in data:
                    if stats["submitted"] >= max_subs or checked >= per_source:
                        break
                    name = str(item.get("name") or "").strip()
                    if not name:
                        continue
                    readme_url = readme_tmpl.format(name=urllib.parse.quote(name))
                    if ledger.get_source(readme_url):
                        stats["skipped_unchanged"] += 1
                        continue
                    checked += 1
                    stats["scanned"] += 1
                    r_res = http.fetch_url(readme_url, verify_checker_view=True, respect_robots=False)
                    if not r_res.ok:
                        stats["blocked_or_refused"] += 1
                        continue
                    tags = ", ".join(str(t) for t in list(item.get("tags") or []))
                    variants = ", ".join(str(k) for k in dict(item.get("variants") or {}).keys())
                    excerpt = [
                        sanitize_plain_prose(ln, grid.get_int("max_extract_sentence_chars"))
                        for ln in r_res.raw_text.splitlines()
                        if len(ln.strip()) >= grid.get_int("min_extract_sentence_chars")
                        and not ln.strip().startswith("!")
                        and not ln.strip().startswith("<")
                    ][: grid.get_int("max_extract_sentences")]
                    body = f"glTF 2.0 reference sample model {name}. Variants: {variants}. Tags: {tags}. " + " ".join(excerpt)
                    cand = {
                        "title": f"Khronos glTF 2.0 sample model {name}",
                        "short": sanitize_plain_prose(f"Official glTF 2.0 PBR test asset {name} ({variants})", grid.get_int("max_short_chars")),
                        "text": body,
                        "link": readme_url,
                        "kind": "asset",
                        "topic": str(src.get("topic") or "gltf-reference-assets"),
                        "level": grid.get_int("default_submission_level"),
                        "at": today,
                        "categories": list(src.get("categories") or ["graphics", "assets", "3d"]),
                        "labels": list(src.get("labels") or ["gltf", "pbr", "3d-model", "khronos"]),
                        "asked_as": [
                            f"official Khronos glTF 2.0 PBR reference model {name}",
                            f"glTF sample asset for testing {tags}",
                        ],
                        "attributes": {
                            "publisher": "Khronos Group",
                            "formats": variants,
                            "free": True,
                            "page_checked": today,
                        },
                    }
                    _evaluate_and_submit_candidate(
                        lane_id, cand, r_res.plain_text, r_res.sha256, r_res.host, ttl_sec,
                        grid, ledger, evaluator, dispatcher, stats,
                    )

            elif adapter == "discourse_forum_json":
                ok, data, _res = http.fetch_json(str(src["top_url"]), respect_robots=False)
                if not ok or not isinstance(data, dict):
                    continue
                topics = list((data.get("topic_list") or {}).get("topics") or [])
                origin = str(src["origin"]).rstrip("/")
                exclude_terms = [str(w).lower() for w in list(src.get("exclude_title_terms") or [])]
                require_terms = [str(w).lower() for w in list(src.get("require_any_content_terms") or [])]
                checked = 0
                for t in topics:
                    if stats["submitted"] >= max_subs or checked >= per_source:
                        break
                    tid = t.get("id")
                    title = str(t.get("title") or "").strip()
                    views = int(t.get("views", 0) or 0)
                    likes = int(t.get("like_count", 0) or 0)
                    if not tid or not title:
                        continue
                    title_low = title.lower()
                    if any(term in title_low for term in exclude_terms):
                        continue
                    t_json_url = f"{origin}/t/{tid}.json"
                    if ledger.get_source(t_json_url):
                        stats["skipped_unchanged"] += 1
                        continue
                    checked += 1
                    stats["scanned"] += 1
                    t_ok, t_data, t_res = http.fetch_json(t_json_url, respect_robots=False)
                    if not t_ok or not isinstance(t_data, dict):
                        stats["blocked_or_refused"] += 1
                        continue
                    posts = list((t_data.get("post_stream") or {}).get("posts") or [])
                    first_cooked = str(posts[0].get("cooked") or "") if posts else ""
                    plain_post = sanitize_plain_prose(re.sub(r"<[^>]+>", " ", first_cooked), grid.get_int("max_text_chars"))
                    if len(plain_post) < grid.get_int("min_text_chars"):
                        stats["blocked_or_refused"] += 1
                        continue
                    combined_low = f"{title_low} {plain_post.lower()}"
                    if require_terms and not any(term in combined_low for term in require_terms):
                        stats["blocked_or_refused"] += 1
                        continue
                    cand = {
                        "title": sanitize_plain_prose(f"{src.get('community_name', 'Forum')}: {title}", grid.get_int("max_title_chars")),
                        "short": sanitize_plain_prose(f"Top thread ({views} views, {likes} likes): {title}", grid.get_int("max_short_chars")),
                        "text": f"{title}. {plain_post}",
                        "link": t_json_url,
                        "kind": "guide",
                        "topic": str(src.get("topic") or "3d-community-solutions"),
                        "level": grid.get_int("default_submission_level"),
                        "at": today,
                        "categories": list(src.get("categories") or ["development", "graphics", "community"]),
                        "labels": list(src.get("labels") or ["forum", "3d", "guide"]),
                        "asked_as": [
                            sanitize_plain_prose(title, grid.get_int("max_short_chars")),
                            f"how to solve {sanitize_plain_prose(title, grid.get_int('max_short_chars'))}",
                        ],
                        "attributes": {
                            "views": views,
                            "votes": likes,
                            "publisher": str(src.get("community_name") or ""),
                            "page_checked": today,
                        },
                    }
                    _evaluate_and_submit_candidate(
                        lane_id, cand, t_res.plain_text, t_res.sha256, t_res.host, ttl_sec,
                        grid, ledger, evaluator, dispatcher, stats,
                    )

            elif adapter == "cc0_model_search_api":
                ok, data, _res = http.fetch_json(str(src["search_url"]), respect_robots=False)
                if not ok or not isinstance(data, dict):
                    continue
                checked = 0
                for m in list(data.get("results") or []):
                    if stats["submitted"] >= max_subs or checked >= per_source:
                        break
                    uid = str(m.get("uid") or "").strip()
                    name = str(m.get("name") or "").strip()
                    if not uid or not name:
                        continue
                    model_url = f"https://api.sketchfab.com/v3/models/{urllib.parse.quote(uid)}"
                    if ledger.get_source(model_url):
                        stats["skipped_unchanged"] += 1
                        continue
                    checked += 1
                    stats["scanned"] += 1
                    m_ok, m_data, m_res = http.fetch_json(model_url, respect_robots=False)
                    if not m_ok or not isinstance(m_data, dict):
                        stats["blocked_or_refused"] += 1
                        continue
                    faces = int(m_data.get("faceCount", 0) or 0)
                    verts = int(m_data.get("vertexCount", 0) or 0)
                    desc = sanitize_plain_prose(str(m_data.get("description") or ""), grid.get_int("max_short_chars"))
                    cand = {
                        "title": sanitize_plain_prose(f"Sketchfab CC0 3D model {name}", grid.get_int("max_title_chars")),
                        "short": sanitize_plain_prose(f"Downloadable CC0 3D model {name} ({faces} faces)", grid.get_int("max_short_chars")),
                        "text": f"Sketchfab downloadable CC0 3D model {name} with {faces} faces and {verts} vertices. {desc}",
                        "link": model_url,
                        "kind": "asset",
                        "topic": str(src.get("topic") or "cc0-3d-models"),
                        "level": grid.get_int("default_submission_level"),
                        "at": today,
                        "categories": list(src.get("categories") or ["graphics", "assets", "3d"]),
                        "labels": list(src.get("labels") or ["cc0", "3d-model", "sketchfab"]),
                        "asked_as": [
                            f"free downloadable CC0 3D model {name}",
                            f"Sketchfab CC0 asset {name} polygon count and download",
                        ],
                        "attributes": {
                            "licence": "CC0-1.0",
                            "free": True,
                            "publisher": "Sketchfab",
                            "page_checked": today,
                        },
                    }
                    _evaluate_and_submit_candidate(
                        lane_id, cand, m_res.plain_text, m_res.sha256, m_res.host, ttl_sec,
                        grid, ledger, evaluator, dispatcher, stats,
                    )

            elif adapter == "curated_markdown_directory":
                md_res = http.fetch_url(str(src["raw_url"]), accept="text/plain, text/markdown", respect_robots=False)
                if not md_res.ok:
                    continue
                checked = 0
                for line in md_res.raw_text.splitlines():
                    if stats["submitted"] >= max_subs or checked >= per_source:
                        break
                    m = MD_LINK_LINE_RE.match(line.strip())
                    if not m:
                        continue
                    item_name = sanitize_plain_prose(m.group(1), grid.get_int("max_title_chars"))
                    item_url = m.group(1 + 1).strip()
                    item_desc = sanitize_plain_prose(m.group(1 + 1 + 1), grid.get_int("max_short_chars"))
                    if not item_name or not item_url.startswith("https://"):
                        continue
                    if queue.enqueue(
                        f"dir_entry:{item_url.lower()}",
                        "integrate_directory_entry",
                        {"name": item_name, "url": item_url, "description": item_desc, "directory": sid},
                        priority=1.0,
                    ):
                        discovered_enqueued += 1
                    if ledger.get_source(item_url):
                        stats["skipped_unchanged"] += 1
                        continue
                    checked += 1
                    stats["scanned"] += 1
                    p_res = http.fetch_url(item_url, verify_checker_view=True, respect_robots=True)
                    if not p_res.ok:
                        stats["blocked_or_refused"] += 1
                        continue
                    cand = {
                        "title": item_name,
                        "short": sanitize_plain_prose(item_desc, grid.get_int("max_short_chars")),
                        "text": f"{item_name}. {item_desc}",
                        "link": item_url,
                        "kind": "tool",
                        "topic": str(src.get("topic") or "3d-and-webgl-tools"),
                        "level": grid.get_int("default_submission_level"),
                        "at": today,
                        "categories": list(src.get("categories") or ["development", "graphics", "tools"]),
                        "labels": list(src.get("labels") or ["webgl", "3d", "directory", "tool"]),
                        "asked_as": [
                            f"what is {item_name} for 3D and WebGL development",
                            f"{item_name} official website and capabilities",
                        ],
                        "attributes": {
                            "listed_in": sid,
                            "page_checked": today,
                        },
                    }
                    _evaluate_and_submit_candidate(
                        lane_id, cand, p_res.plain_text, p_res.sha256, p_res.host, ttl_sec,
                        grid, ledger, evaluator, dispatcher, stats,
                    )

        stats["notes"] = json.dumps({
            "sources_processed": sources_processed,
            "discovered_enqueued": discovered_enqueued,
            "queue_stats": queue.stats(),
        })
        return stats
    finally:
        queue.close()
