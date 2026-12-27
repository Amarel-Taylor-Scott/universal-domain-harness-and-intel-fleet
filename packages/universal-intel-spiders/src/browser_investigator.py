"""Headless Chromium browser investigator plus /llms.txt, /sitemap.xml, and JSON-LD extractor.

Strictly honors robots.txt, never touches CAPTCHAs, login walls, or private hosts,
stores local evidence snapshots, and submits only plain-verifiable backing URLs so
live acceptance stays high. Zero hardcoded magic scalars and domain-agnostic code.
"""
from __future__ import annotations

import json
import re
import urllib.parse
from pathlib import Path
from typing import Any

from .dispatcher import IntelDispatcher
from .evaluator import LocalBitEvaluator, sanitize_plain_prose
from .grid_config import NodeGrid
from .http_client import PoliteHttpClient, sha256_text
from .state_ledger import StateLedger, utc_epoch, utc_now_iso


BOT_WALL_RE = re.compile(
    r"just a moment|attention required|verify you are human|captcha|turnstile|access denied|sign in to continue|log in to continue",
    re.I,
)
DISCOVERY_LINK_RE = re.compile(r"pricing|plans?|fees?|quotas?|changelog|release|llms|docs|api|license|terms", re.I)
SITEMAP_LOC_RE = re.compile(r"<loc>\s*(https://[^<\s]+)\s*</loc>", re.I)


def load_rotating_target_packs(pkg_root: Path, packs_rel: str, ledger: StateLedger, grid: NodeGrid) -> list[dict[str, Any]]:
    """Load a rotating deterministic slice of declarative target packs from config/target_packs/."""
    packs_dir = pkg_root / packs_rel
    files = sorted(packs_dir.glob("*.json")) if packs_dir.exists() else []
    if not files:
        return []
    rotate_n = min(len(files), grid.get_int("packs_rotated_per_run"))
    runs_done = int(ledger.summary_stats().get("total_runs", 0))
    start = runs_done % len(files)
    picked: list[dict[str, Any]] = []
    for idx in range(rotate_n):
        f = files[(start + idx) % len(files)]
        picked.append(json.loads(f.read_text(encoding="utf-8")))
    return picked


def _extract_jsonld_summaries(jsonld_blocks: list[str], max_chars: int) -> list[str]:
    summaries: list[str] = []
    for raw in jsonld_blocks:
        try:
            obj = json.loads(raw)
        except Exception:
            continue
        nodes = obj if isinstance(obj, list) else (list(obj.get("@graph") or []) if isinstance(obj, dict) and "@graph" in obj else [obj])
        for node in nodes:
            if not isinstance(node, dict):
                continue
            ntype = str(node.get("@type") or "")
            name = str(node.get("name") or "")
            desc = str(node.get("description") or "")
            offers = node.get("offers")
            offer_parts: list[str] = []
            if isinstance(offers, dict):
                offers = [offers]
            if isinstance(offers, list):
                for off in offers:
                    if not isinstance(off, dict):
                        continue
                    price = off.get("price")
                    curr = str(off.get("priceCurrency") or "USD")
                    oname = str(off.get("name") or "")
                    if price is not None:
                        offer_parts.append(f"{oname} {price} {curr}".strip())
            if offer_parts or (name and desc and ntype in ("SoftwareApplication", "Product", "Service", "Dataset", "FAQPage")):
                line = f"{name} ({ntype}): {desc} {' '.join(offer_parts)}".strip()
                summaries.append(sanitize_plain_prose(line, max_chars))
    return summaries


def _probe_llms_and_sitemap(
    origin: str,
    http: PoliteHttpClient,
    grid: NodeGrid,
) -> tuple[list[str], str, str]:
    """Check /llms.txt and /sitemap.xml on a target origin for official docs and pricing URLs."""
    discovered: list[str] = []
    llms_url = f"{origin}/llms.txt"
    llms_text = ""
    res_llms = http.fetch_url(llms_url, accept="text/plain, text/markdown", respect_robots=True)
    if res_llms.ok and len(res_llms.plain_text) >= grid.get_int("min_text_chars") and "html" not in res_llms.content_type:
        llms_text = res_llms.plain_text
        for found_url in re.findall(r"https://[^\s)\"'>]+", res_llms.raw_text):
            if DISCOVERY_LINK_RE.search(found_url) and found_url not in discovered:
                discovered.append(found_url)
            if len(discovered) >= grid.get_int("browser_max_discovered_links_per_page"):
                break

    sm_url = f"{origin}/sitemap.xml"
    res_sm = http.fetch_url(sm_url, accept="application/xml, text/xml", respect_robots=True)
    if res_sm.ok and "<urlset" in res_sm.raw_text.lower():
        for loc in SITEMAP_LOC_RE.findall(res_sm.raw_text):
            if DISCOVERY_LINK_RE.search(loc) and loc not in discovered:
                discovered.append(loc)
            if len(discovered) >= grid.get_int("browser_max_discovered_links_per_page"):
                break

    return discovered, llms_url if llms_text else "", llms_text


def _render_page_in_browser(url: str, grid: NodeGrid) -> dict[str, Any]:
    """Render one public URL in a fresh headless Chromium context with zero cookies/persistence."""
    from playwright.sync_api import sync_playwright

    nav_ms = grid.get_int("browser_nav_timeout_ms")
    settle_ms = grid.get_int("browser_settle_ms")
    max_links = grid.get_int("browser_max_discovered_links_per_page")
    max_ev = grid.get_int("browser_evidence_max_chars")

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent=str(grid.get("user_agent")),
            service_workers="block",
            accept_downloads=False,
        )
        page = context.new_page()
        try:
            try:
                page.goto(url, wait_until="networkidle", timeout=nav_ms)
            except Exception:
                page.goto(url, wait_until="load", timeout=nav_ms)
            page.wait_for_timeout(settle_ms)
            payload = page.evaluate(
                """(maxLinks) => {
                    const title = document.title || '';
                    const text = (document.body && document.body.innerText) ? document.body.innerText : '';
                    const jsonld = Array.from(document.querySelectorAll('script[type="application/ld+json"]'))
                        .map(s => s.textContent || '')
                        .filter(Boolean);
                    const links = Array.from(document.querySelectorAll('a[href]'))
                        .map(a => a.href)
                        .filter(h => h && h.startsWith('https://'))
                        .slice(0, maxLinks * 4);
                    const hasPassword = Boolean(document.querySelector('input[type="password"]'));
                    return { title, text, jsonld, links, hasPassword };
                }""",
                max_links,
            )
            title = str(payload.get("title") or "")
            rendered_text = str(payload.get("text") or "")[:max_ev]
            wall_hit = bool(BOT_WALL_RE.search(title + " " + rendered_text[: grid.get_int("max_text_chars")]))
            return {
                "ok": not wall_hit and not bool(payload.get("hasPassword")),
                "wall_or_login": wall_hit or bool(payload.get("hasPassword")),
                "title": title,
                "rendered_text": rendered_text,
                "jsonld": list(payload.get("jsonld") or []),
                "links": list(payload.get("links") or []),
            }
        except Exception as exc:
            return {"ok": False, "wall_or_login": False, "error": type(exc).__name__}
        finally:
            context.close()
            browser.close()


def run_browser_and_sitemap_stream(
    lane_id: str,
    lane_cfg: dict[str, Any],
    grid: NodeGrid,
    ledger: StateLedger,
    http: PoliteHttpClient,
    evaluator: LocalBitEvaluator,
    dispatcher: IntelDispatcher,
) -> dict[str, Any]:
    """Multi-hop browser, /llms.txt, /sitemap.xml, and JSON-LD investigator across rotating target packs."""
    from .streams import _evaluate_and_submit_candidate, _new_stats, extract_grounded_fact_sentences, ttl_seconds_for_tier

    pkg_root = Path(__file__).resolve().parent.parent
    evidence_dir = pkg_root / "state" / "browser_evidence"
    evidence_dir.mkdir(parents=True, exist_ok=True)

    stats = _new_stats()
    ttl_sec = ttl_seconds_for_tier(grid, str(lane_cfg.get("ttl_tier", "standard")))
    max_subs = grid.get_int("max_submissions_per_lane_run")
    max_pages = grid.get_int("browser_max_pages_per_run")
    today = utc_now_iso()[: len("YYYY-MM-DD")]

    packs = load_rotating_target_packs(pkg_root, str(lane_cfg.get("target_packs_dir", "config/target_packs")), ledger, grid)
    pages_rendered = 0
    seen_origins: set[str] = set()
    llms_found = 0
    evidence_saved = 0

    for pack in packs:
        pack_label = str(pack.get("pack_label") or pack.get("pack_id") or "general")
        domains = list(pack.get("domains") or ["business"])
        for raw_url in list(pack.get("browser_and_sitemap_urls") or []):
            if stats["submitted"] >= max_subs or pages_rendered >= max_pages:
                break
            parsed = urllib.parse.urlsplit(str(raw_url))
            host = (parsed.hostname or "").lower()
            origin = f"https://{host}"
            if not host:
                continue

            # Strategy 1: /llms.txt & /sitemap.xml discovery once per origin
            if origin not in seen_origins:
                seen_origins.add(origin)
                _disc_links, llms_url, llms_text = _probe_llms_and_sitemap(origin, http, grid)
                if llms_url and llms_text and not ledger.get_source(llms_url):
                    llms_found += 1
                    stats["scanned"] += 1
                    summary_lines = [
                        sanitize_plain_prose(ln, grid.get_int("max_extract_sentence_chars"))
                        for ln in llms_text.splitlines()
                        if len(ln.strip()) >= grid.get_int("min_extract_sentence_chars")
                    ][: grid.get_int("max_extract_sentences")]
                    if summary_lines:
                        cand_llms = {
                            "title": f"{host} llms.txt official documentation index",
                            "short": sanitize_plain_prose(f"Official llms.txt machine index for {host}", grid.get_int("max_short_chars")),
                            "text": " ".join(summary_lines),
                            "link": llms_url,
                            "kind": "guide",
                            "topic": f"{domains[0]}-documentation",
                            "level": grid.get_int("default_submission_level"),
                            "at": today,
                            "categories": ["documentation", "tools", domains[0]],
                            "labels": ["llms-txt", "docs", host.split(".")[0], domains[0]],
                            "asked_as": [
                                f"where is the official llms.txt documentation index for {host}",
                                f"machine readable docs and API map for {host}",
                            ],
                            "attributes": {
                                "publisher": host,
                                "source_type": "llms_txt",
                                "page_checked": today,
                            },
                        }
                        _evaluate_and_submit_candidate(
                            lane_id, cand_llms, llms_text, sha256_text(llms_text), host, ttl_sec,
                            grid, ledger, evaluator, dispatcher, stats,
                        )

            existing = ledger.get_source(str(raw_url))
            if existing and float(existing.get("next_check_at", 0.0)) > utc_epoch():
                stats["skipped_unchanged"] += 1
                continue

            # Polite robots check before headless Chromium ever opens the URL
            if not http._check_robots(str(raw_url)) or http._is_host_in_cooldown(host):
                stats["blocked_or_refused"] += 1
                continue

            pages_rendered += 1
            stats["scanned"] += 1
            br = _render_page_in_browser(str(raw_url), grid)
            if not br.get("ok"):
                stats["blocked_or_refused"] += 1
                continue

            jsonld_lines = _extract_jsonld_summaries(list(br.get("jsonld") or []), grid.get_int("max_extract_sentence_chars"))
            dom_sentences = extract_grounded_fact_sentences(str(br.get("rendered_text") or ""), grid)
            ev_sha = sha256_text(str(raw_url))[: grid.get_int("hash_prefix_chars")]
            ev_record = {
                "url": str(raw_url),
                "host": host,
                "pack_label": pack_label,
                "checked_at": utc_now_iso(),
                "title": br.get("title", ""),
                "jsonld_summaries": jsonld_lines,
                "dom_fact_sentences": dom_sentences,
                "discovered_links": [u for u in list(br.get("links") or []) if DISCOVERY_LINK_RE.search(u)][: grid.get_int("browser_max_discovered_links_per_page")],
            }
            (evidence_dir / f"{ev_sha}.json").write_text(json.dumps(ev_record, indent=1) + "\n", encoding="utf-8")
            evidence_saved += 1

            # Verify against exact plain HTTP response before submitting so live checker accepts cleanly
            plain_res = http.fetch_url(str(raw_url), verify_checker_view=True)
            if not plain_res.ok:
                stats["blocked_or_refused"] += 1
                continue

            plain_sentences = extract_grounded_fact_sentences(plain_res.plain_text, grid)
            if not plain_sentences:
                ledger.upsert_source(str(raw_url), lane_id, host, plain_res.sha256, "", plain_res.status, utc_epoch() + ttl_sec, latest_remote_state="browser_kept_js_only")
                stats["blocked_or_refused"] += 1
                continue

            page_title = sanitize_plain_prose(str(br.get("title") or f"{host} official page"), grid.get_int("max_title_chars"))
            cand = {
                "title": page_title,
                "short": sanitize_plain_prose(plain_sentences[0], grid.get_int("max_short_chars")),
                "text": " ".join(plain_sentences),
                "link": str(raw_url),
                "kind": "market",
                "topic": f"{domains[0]}-pricing-and-docs",
                "level": grid.get_int("default_submission_level"),
                "at": today,
                "categories": ["business", "tools", domains[0]],
                "labels": [host.split(".")[0], "pricing", domains[0], "browser-verified"],
                "asked_as": [
                    f"what are the current plans and rates on {host}",
                    f"{page_title} verified pricing and terms",
                ],
                "attributes": {
                    "publisher": host,
                    "source_type": "browser_and_plain_verified",
                    "page_checked": today,
                },
            }
            _evaluate_and_submit_candidate(
                lane_id, cand, plain_res.plain_text, plain_res.sha256, host, ttl_sec,
                grid, ledger, evaluator, dispatcher, stats,
            )

    stats["notes"] = json.dumps({
        "packs_scanned": [p.get("pack_id") for p in packs],
        "pages_rendered": pages_rendered,
        "llms_txt_found": llms_found,
        "evidence_bundles_saved": evidence_saved,
    })
    return stats
