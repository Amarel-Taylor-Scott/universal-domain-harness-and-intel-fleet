"""Universal persistent multi-stream collectors, analyzers, enrichers, and auditors.

All target URLs, APIs, queries, topics, and metadata are loaded strictly as data
from spider_targets_grid.json. All operational thresholds, caps, and intervals
are resolved from NodeGrid (zero hardcoded magic scalars, domain-agnostic code).
"""
from __future__ import annotations

import json
import re
import urllib.parse
from typing import Any

from .dispatcher import IntelDispatcher
from .evaluator import LocalBitEvaluator, sanitize_plain_prose
from .grid_config import NodeGrid
from .http_client import PoliteHttpClient, github_blob_to_raw, sha256_text
from .state_ledger import StateLedger, utc_epoch, utc_now_iso


PRICE_OR_RATE_RE = re.compile(
    r"(?:\$\s?\d[\d,]*(?:\.\d+)?|\b\d+(?:\.\d+)?\s?%|\bfree\b|\bper\s+(?:month|year|user|seat|route|gb|million|request|minute|hour|day)\b|/mo\b|/month\b|/year\b|\btrial\b|\bplan\b|\btier\b)",
    re.I,
)
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+|\s+\|\s+|\s{2,}")
EXTERNAL_ASSET_RE = re.compile(r"https?://[^\s\"']+\.(?:glb|gltf|hdr|exr|jpg|jpeg|png|webp|mp3|wav|ogg)\b", re.I)
CAMEL_SPLIT_RE = re.compile(r"([a-z0-9])([A-Z])")
CODE_BLOCK_RE = re.compile(r"```([a-zA-Z0-9_+-]*)\n(.*?)```", re.DOTALL)
SECRET_RE = re.compile(r"(?:sk|pk|rk)_(?:live|test)_|ghp_|github_pat_|AKIA[0-9A-Z]{16}|[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}", re.I)


def ttl_seconds_for_tier(grid: NodeGrid, tier: str) -> float:
    units = dict(grid.get("time_unit_seconds"))
    day_sec = float(units["day"])
    if tier == "fast":
        return float(grid.get_int("freshness_ttl_days_fast")) * day_sec
    if tier == "slow":
        return float(grid.get_int("freshness_ttl_days_slow")) * day_sec
    return float(grid.get_int("freshness_ttl_days_standard")) * day_sec


def split_camel_symbol(symbol: str) -> str:
    spaced = CAMEL_SPLIT_RE.sub(r"\1 \2", symbol)
    return re.sub(r"[_-]+", " ", spaced).strip()


def extract_grounded_fact_sentences(plain_text: str, grid: NodeGrid) -> list[str]:
    """Select concise verbatim sentences containing concrete numbers, rates, or plan terms."""
    min_len = grid.get_int("min_extract_sentence_chars")
    max_len = grid.get_int("max_extract_sentence_chars")
    max_keep = grid.get_int("max_extract_sentences")
    chunks = SENTENCE_SPLIT_RE.split(plain_text)
    scored: list[tuple[int, str]] = []
    seen: set[str] = set()
    for raw in chunks:
        cleaned = sanitize_plain_prose(raw, max_len)
        if len(cleaned) < min_len:
            continue
        low = cleaned.lower()
        if low in seen or "cookie" in low or "privacy policy" in low or "accept all" in low:
            continue
        matches = PRICE_OR_RATE_RE.findall(cleaned)
        if not matches:
            continue
        seen.add(low)
        scored.append((len(matches), cleaned))
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [text for _score, text in scored[:max_keep]]


def extract_first_safe_code_snippet(markdown_text: str, max_chars: int) -> tuple[str, str]:
    for lang, body in CODE_BLOCK_RE.findall(markdown_text or ""):
        code = body.strip()
        if not code or len(code) > max_chars or SECRET_RE.search(code) or "<script" in code.lower():
            continue
        norm_lang = (lang or "text").strip().lower()
        if norm_lang in ("py", "py3", "python3"):
            norm_lang = "python"
        elif norm_lang == "js":
            norm_lang = "javascript"
        elif norm_lang == "ts":
            norm_lang = "typescript"
        if norm_lang in ("sh", "bash", "shell") and len(code.splitlines()) <= 1:
            continue
        return code, norm_lang
    return "", ""


def _new_stats() -> dict[str, Any]:
    return {
        "scanned": 0,
        "changed": 0,
        "local_passed": 0,
        "remote_checked": 0,
        "submitted": 0,
        "enriched": 0,
        "artifacts_attached": 0,
        "skipped_unchanged": 0,
        "blocked_or_refused": 0,
        "notes": "",
    }


def _evaluate_and_submit_candidate(
    lane_id: str,
    candidate: dict[str, Any],
    backing_plain_text: str,
    content_sha: str,
    host: str,
    ttl_sec: float,
    grid: NodeGrid,
    ledger: StateLedger,
    evaluator: LocalBitEvaluator,
    dispatcher: IntelDispatcher,
    stats: dict[str, Any],
    artifact_name: str = "",
    artifact_body: str = "",
) -> bool:
    """Common grounded evaluation, deduplication, submission, and ledger recording pipeline."""
    url = str(candidate.get("link") or "")
    existing = ledger.get_source(url)
    extracted_sha = sha256_text(str(candidate.get("title", "")) + "|" + str(candidate.get("text", "")))
    if existing and str(existing.get("extracted_sha256") or "") == extracted_sha and ledger.has_submitted_content_hash(url, extracted_sha):
        stats["skipped_unchanged"] += 1
        ledger.upsert_source(
            url, lane_id, host, content_sha, extracted_sha,
            int(grid.get("http_status_codes")["ok"]),
            utc_epoch() + ttl_sec,
            changed=False,
        )
        return False

    supersedes = url if (existing and str(existing.get("extracted_sha256") or "")) else ""
    if supersedes:
        conns = list(candidate.get("connections") or [])
        conns.append({"to": url, "kind": "newer_than", "why": "Updated snapshot after detected source change."})
        candidate["connections"] = conns

    stats["changed"] += 1
    ev = evaluator.evaluate(candidate, backing_plain_text)
    if not ev.passed:
        stats["blocked_or_refused"] += 1
        ledger.upsert_source(
            url, lane_id, host, content_sha, extracted_sha,
            int(grid.get("http_status_codes")["ok"]),
            utc_epoch() + ttl_sec,
            latest_remote_state=f"local_skip:{ev.reason}",
            changed=False,
        )
        return False

    stats["local_passed"] += 1
    stats["remote_checked"] += 1
    ok, _score, remote_id, _resp = dispatcher.submit_bit(
        lane_id, ev.sanitized_bit, host, extracted_sha, ev.measure_metrics, supersedes_url=supersedes,
    )
    ledger.upsert_source(
        url, lane_id, host, content_sha, extracted_sha,
        int(grid.get("http_status_codes")["ok"]),
        utc_epoch() + ttl_sec,
        latest_bit_id=remote_id,
        latest_remote_state="waiting" if ok else "refused_or_skipped",
        changed=ok,
    )
    if ok:
        stats["submitted"] += 1
        if artifact_name and artifact_body and remote_id and remote_id != "dry_run":
            a_ok, _a_resp = dispatcher.attach_inline_artifact(lane_id, remote_id, artifact_name, artifact_body)
            if a_ok:
                stats["artifacts_attached"] += 1
        return True
    stats["blocked_or_refused"] += 1
    return False


def run_static_page_diff_stream(
    lane_id: str,
    lane_cfg: dict[str, Any],
    grid: NodeGrid,
    ledger: StateLedger,
    http: PoliteHttpClient,
    evaluator: LocalBitEvaluator,
    dispatcher: IntelDispatcher,
) -> dict[str, Any]:
    """Stream handler for official static public pricing, fee, and quota pages."""
    stats = _new_stats()
    ttl_sec = ttl_seconds_for_tier(grid, str(lane_cfg.get("ttl_tier", "standard")))
    max_subs = grid.get_int("max_submissions_per_lane_run")
    today = utc_now_iso()[: len("YYYY-MM-DD")]

    for target in list(lane_cfg.get("targets") or []):
        if stats["submitted"] >= max_subs:
            break
        url = str(target["url"])
        existing = ledger.get_source(url)
        if existing and float(existing.get("next_check_at", 0.0)) > utc_epoch():
            stats["skipped_unchanged"] += 1
            continue

        stats["scanned"] += 1
        res = http.fetch_url(url, verify_checker_view=True)
        if not res.ok:
            stats["blocked_or_refused"] += 1
            continue

        sentences = extract_grounded_fact_sentences(res.plain_text, grid)
        if not sentences:
            stats["blocked_or_refused"] += 1
            ledger.upsert_source(url, lane_id, res.host, res.sha256, "", res.status, utc_epoch() + ttl_sec)
            continue

        body = " ".join(sentences)
        candidate = {
            "title": str(target["title_prefix"]),
            "short": sanitize_plain_prose(sentences[0], grid.get_int("max_short_chars")),
            "text": body,
            "link": url,
            "kind": str(target.get("kind", "market")),
            "topic": str(target.get("topic", "market-pricing")),
            "level": grid.get_int("default_submission_level"),
            "at": today,
            "categories": list(target.get("categories") or []),
            "labels": list(target.get("labels") or []),
            "asked_as": list(target.get("asked_as") or []),
            "attributes": {
                "page_checked": today,
                "source_type": "official_public_page",
                "profile_slug": str(target.get("slug", "")),
            },
        }
        _evaluate_and_submit_candidate(
            lane_id, candidate, res.plain_text, res.sha256, res.host, ttl_sec,
            grid, ledger, evaluator, dispatcher, stats,
        )
    return stats


def run_public_api_feed_stream(
    lane_id: str,
    lane_cfg: dict[str, Any],
    grid: NodeGrid,
    ledger: StateLedger,
    http: PoliteHttpClient,
    evaluator: LocalBitEvaluator,
    dispatcher: IntelDispatcher,
) -> dict[str, Any]:
    """Stream handler for primary public government and security JSON feeds."""
    stats = _new_stats()
    ttl_sec = ttl_seconds_for_tier(grid, str(lane_cfg.get("ttl_tier", "fast")))
    max_subs = grid.get_int("max_submissions_per_lane_run")
    today = utc_now_iso()[: len("YYYY-MM-DD")]

    for feed in list(lane_cfg.get("feeds") or []):
        if stats["submitted"] >= max_subs:
            break
        adapter = str(feed.get("adapter", ""))
        feed_url = str(feed.get("url", ""))
        limit = int(feed.get("max_items_per_scan", max_subs))
        ok, data, res = http.fetch_json(feed_url, respect_robots=False)
        if not ok or data is None:
            stats["blocked_or_refused"] += 1
            continue

        if adapter == "federal_register_json":
            docs = list(data.get("results") or [])[:limit]
            for doc in docs:
                if stats["submitted"] >= max_subs:
                    break
                doc_num = str(doc.get("document_number") or "").strip()
                if not doc_num:
                    continue
                detail_url = f"https://www.federalregister.gov/api/v1/documents/{urllib.parse.quote(doc_num)}.json"
                if ledger.get_source(detail_url):
                    stats["skipped_unchanged"] += 1
                    continue
                stats["scanned"] += 1
                d_ok, d_json, d_res = http.fetch_json(detail_url, respect_robots=False)
                if not d_ok or not isinstance(d_json, dict):
                    stats["blocked_or_refused"] += 1
                    continue
                title = sanitize_plain_prose(str(d_json.get("title") or ""), grid.get_int("max_title_chars"))
                abstract = sanitize_plain_prose(str(d_json.get("abstract") or ""), grid.get_int("max_text_chars"))
                pub_date = str(d_json.get("publication_date") or today)
                eff_date = str(d_json.get("effective_on") or "")
                agency_names = [str(a.get("name") or "") for a in list(d_json.get("agencies") or []) if a.get("name")]
                agency_str = ", ".join(agency_names[: grid.get_int("max_categories_per_bit")])
                text = f"Federal Register document {doc_num} published {pub_date} by {agency_str}. {abstract}"
                if eff_date:
                    text = f"{text} Effective date {eff_date}."
                candidate = {
                    "title": f"{title} ({doc_num})",
                    "short": sanitize_plain_prose(f"Federal rule {doc_num} by {agency_str} published {pub_date}", grid.get_int("max_short_chars")),
                    "text": text,
                    "link": detail_url,
                    "kind": str(feed.get("kind", "rule")),
                    "topic": str(feed.get("topic", "federal-business-rules")),
                    "level": grid.get_int("default_submission_level"),
                    "at": pub_date,
                    "categories": list(feed.get("categories") or []),
                    "labels": list(feed.get("labels") or []),
                    "asked_as": [
                        f"what is Federal Register rule {doc_num}",
                        f"latest {agency_str} federal business regulation {pub_date}",
                    ],
                    "attributes": {
                        "doc_id": doc_num,
                        "published": pub_date,
                        "publisher": agency_str,
                        "page_checked": today,
                    },
                }
                _evaluate_and_submit_candidate(
                    lane_id, candidate, d_res.plain_text, d_res.sha256, d_res.host, ttl_sec,
                    grid, ledger, evaluator, dispatcher, stats,
                )

        elif adapter == "openfda_enforcement_json":
            rows = list(data.get("results") or [])[:limit]
            for row in rows:
                if stats["submitted"] >= max_subs:
                    break
                rec_num = str(row.get("recall_number") or "").strip()
                if not rec_num:
                    continue
                detail_url = f"https://api.fda.gov/food/enforcement.json?search=recall_number:{urllib.parse.quote(rec_num)}"
                if ledger.get_source(detail_url):
                    stats["skipped_unchanged"] += 1
                    continue
                stats["scanned"] += 1
                d_ok, _d_json, d_res = http.fetch_json(detail_url, respect_robots=False)
                if not d_ok:
                    stats["blocked_or_refused"] += 1
                    continue
                firm = str(row.get("recalling_firm") or "")
                classification = str(row.get("classification") or "")
                reason = str(row.get("reason_for_recall") or "")
                product = str(row.get("product_description") or "")
                dist = str(row.get("distribution_pattern") or "")
                rdate = str(row.get("report_date") or "")
                title = f"FDA food recall {rec_num} {firm} {classification}"
                text = f"FDA enforcement recall {rec_num} ({classification}) for {firm}. Product: {product}. Reason: {reason}. Distribution: {dist}. Report date {rdate}."
                candidate = {
                    "title": title,
                    "short": sanitize_plain_prose(f"FDA {classification} recall {rec_num} by {firm}", grid.get_int("max_short_chars")),
                    "text": text,
                    "link": detail_url,
                    "kind": str(feed.get("kind", "rule")),
                    "topic": str(feed.get("topic", "food-safety-recalls")),
                    "level": grid.get_int("default_submission_level"),
                    "at": today,
                    "categories": list(feed.get("categories") or []),
                    "labels": list(feed.get("labels") or []),
                    "asked_as": [
                        f"FDA food recall {rec_num} details and distribution",
                        f"{firm} food safety recall reason and classification",
                    ],
                    "attributes": {
                        "doc_id": rec_num,
                        "vendor": firm,
                        "status": str(row.get("status") or ""),
                        "page_checked": today,
                    },
                }
                _evaluate_and_submit_candidate(
                    lane_id, candidate, d_res.plain_text, d_res.sha256, d_res.host, ttl_sec,
                    grid, ledger, evaluator, dispatcher, stats,
                )

        elif adapter == "cpsc_recalls_json" and isinstance(data, list):
            for row in data[:limit]:
                if stats["submitted"] >= max_subs:
                    break
                rec_num = str(row.get("RecallNumber") or "").strip()
                if not rec_num:
                    continue
                detail_url = f"https://www.saferproducts.gov/RestWebServices/Recall?format=json&RecallNumber={urllib.parse.quote(rec_num)}"
                if ledger.get_source(detail_url):
                    stats["skipped_unchanged"] += 1
                    continue
                stats["scanned"] += 1
                d_ok, _d_json, d_res = http.fetch_json(detail_url, respect_robots=False)
                if not d_ok:
                    stats["blocked_or_refused"] += 1
                    continue
                rtitle = str(row.get("Title") or "")
                desc = str(row.get("Description") or "")
                hazards = " ".join(str(h.get("Name") or "") for h in list(row.get("Hazards") or []))
                remedies = " ".join(str(rm.get("Name") or "") for rm in list(row.get("Remedies") or []))
                rdate = str(row.get("RecallDate") or "")[: len("YYYY-MM-DD")]
                text = f"CPSC recall {rec_num} dated {rdate}. {desc} Hazard: {hazards}. Remedy: {remedies}."
                candidate = {
                    "title": f"CPSC recall {rec_num} {rtitle}",
                    "short": sanitize_plain_prose(f"CPSC safety recall {rec_num}: {rtitle}", grid.get_int("max_short_chars")),
                    "text": text,
                    "link": detail_url,
                    "kind": str(feed.get("kind", "rule")),
                    "topic": str(feed.get("topic", "product-safety-recalls")),
                    "level": grid.get_int("default_submission_level"),
                    "at": rdate if len(rdate) == len("YYYY-MM-DD") else today,
                    "categories": list(feed.get("categories") or []),
                    "labels": list(feed.get("labels") or []),
                    "asked_as": [
                        f"CPSC recall {rec_num} hazard and remedy",
                        f"is {rtitle} recalled by CPSC",
                    ],
                    "attributes": {
                        "doc_id": rec_num,
                        "remedy": sanitize_plain_prose(remedies, grid.get_int("max_short_chars")),
                        "page_checked": today,
                    },
                }
                _evaluate_and_submit_candidate(
                    lane_id, candidate, d_res.plain_text, d_res.sha256, d_res.host, ttl_sec,
                    grid, ledger, evaluator, dispatcher, stats,
                )

        elif adapter == "cisa_kev_json" and isinstance(data, dict):
            vulns = list(data.get("vulnerabilities") or [])
            vulns.sort(key=lambda v: str(v.get("dateAdded") or ""), reverse=True)
            for v in vulns[:limit]:
                if stats["submitted"] >= max_subs:
                    break
                cve = str(v.get("cveID") or "").strip()
                if not cve:
                    continue
                detail_url = f"https://services.nvd.nist.gov/rest/json/cves/2.0?cveId={urllib.parse.quote(cve)}"
                if ledger.get_source(detail_url):
                    stats["skipped_unchanged"] += 1
                    continue
                stats["scanned"] += 1
                d_ok, d_json, d_res = http.fetch_json(detail_url, respect_robots=False)
                if not d_ok or not isinstance(d_json, dict):
                    stats["blocked_or_refused"] += 1
                    continue
                nvd_list = list(d_json.get("vulnerabilities") or [])
                nvd_cve = dict(nvd_list[0].get("cve") or {}) if nvd_list else {}
                en_descs = [
                    str(item.get("value") or "")
                    for item in list(nvd_cve.get("descriptions") or [])
                    if str(item.get("lang") or "").lower() == "en"
                ]
                nvd_desc = sanitize_plain_prose(en_descs[0] if en_descs else "", grid.get_int("max_text_chars"))
                vendor = str(v.get("vendorProject") or "")
                product = str(v.get("product") or "")
                due = str(v.get("dueDate") or "")
                added = str(v.get("dateAdded") or today)
                published = str(nvd_cve.get("published") or added)[: len("YYYY-MM-DD")]
                text = f"{cve} published {published}. {nvd_desc}"
                candidate = {
                    "title": f"{cve} {vendor} {product}",
                    "short": sanitize_plain_prose(f"{cve} in {vendor} {product} (CISA KEV due {due})", grid.get_int("max_short_chars")),
                    "text": text,
                    "link": detail_url,
                    "kind": str(feed.get("kind", "rule")),
                    "topic": str(feed.get("topic", "security-advisories")),
                    "level": grid.get_int("default_submission_level"),
                    "at": published,
                    "categories": list(feed.get("categories") or []),
                    "labels": list(feed.get("labels") or []),
                    "asked_as": [
                        f"how to remediate {cve} in {vendor} {product}",
                        f"{cve} CISA KEV vulnerability details and due date",
                    ],
                    "attributes": {
                        "cve_id": cve,
                        "vendor": vendor,
                        "product": product,
                        "due_date": due,
                        "remedy": sanitize_plain_prose(str(v.get("requiredAction") or ""), grid.get_int("max_short_chars")),
                        "page_checked": today,
                    },
                }
                _evaluate_and_submit_candidate(
                    lane_id, candidate, d_res.plain_text, d_res.sha256, d_res.host, ttl_sec,
                    grid, ledger, evaluator, dispatcher, stats,
                )
    return stats


def run_ecosystem_release_stream(
    lane_id: str,
    lane_cfg: dict[str, Any],
    grid: NodeGrid,
    ledger: StateLedger,
    http: PoliteHttpClient,
    evaluator: LocalBitEvaluator,
    dispatcher: IntelDispatcher,
) -> dict[str, Any]:
    """Stream handler for official GitHub Releases and PyPI package metadata."""
    stats = _new_stats()
    ttl_sec = ttl_seconds_for_tier(grid, str(lane_cfg.get("ttl_tier", "fast")))
    max_subs = grid.get_int("max_submissions_per_lane_run")
    today = utc_now_iso()[: len("YYYY-MM-DD")]

    for entry in list(lane_cfg.get("repositories") or []):
        if stats["submitted"] >= max_subs:
            break
        repo = str(entry["repo"])
        api_url = f"https://api.github.com/repos/{repo}/releases/latest"
        ok, rel, _api_res = http.fetch_json(api_url, use_github_auth=True, respect_robots=False)
        if not ok or not isinstance(rel, dict):
            continue
        tag = str(rel.get("tag_name") or "").strip()
        html_url = str(rel.get("html_url") or "").strip()
        if not tag or not html_url:
            continue
        if ledger.get_source(html_url):
            stats["skipped_unchanged"] += 1
            continue

        stats["scanned"] += 1
        page_res = http.fetch_url(html_url, verify_checker_view=True)
        if not page_res.ok:
            stats["blocked_or_refused"] += 1
            continue

        pub = str(rel.get("published_at") or today)[: len("YYYY-MM-DD")]
        body_clean = sanitize_plain_prose(str(rel.get("body") or ""), grid.get_int("max_text_chars"))
        repo_short = repo.split("/")[-1]
        text = f"Official release {tag} of {repo} published {pub}. {body_clean}"
        candidate = {
            "title": f"{repo_short} release {tag} changelog and updates",
            "short": sanitize_plain_prose(f"{repo} official release {tag} published {pub}", grid.get_int("max_short_chars")),
            "text": text,
            "link": html_url,
            "kind": "release",
            "topic": str(entry.get("topic", "software-releases")),
            "level": grid.get_int("default_submission_level"),
            "at": pub,
            "categories": list(entry.get("categories") or ["development", "tools"]),
            "labels": [repo_short.lower(), "release", "changelog", str(entry.get("ecosystem", "software"))],
            "asked_as": [
                f"what changed in {repo_short} {tag}",
                f"{repo_short} latest release version and breaking changes",
            ],
            "attributes": {
                "repository": repo,
                "version": tag,
                "published": pub,
                "page_checked": today,
            },
        }
        _evaluate_and_submit_candidate(
            lane_id, candidate, page_res.plain_text, page_res.sha256, page_res.host, ttl_sec,
            grid, ledger, evaluator, dispatcher, stats,
        )

    for pkg in list(lane_cfg.get("pypi_packages") or []):
        if stats["submitted"] >= max_subs:
            break
        name = str(pkg["name"])
        json_url = f"https://pypi.org/pypi/{urllib.parse.quote(name)}/json"
        existing = ledger.get_source(json_url)
        if existing and float(existing.get("next_check_at", 0.0)) > utc_epoch():
            stats["skipped_unchanged"] += 1
            continue
        stats["scanned"] += 1
        ok, data, res = http.fetch_json(json_url, respect_robots=False)
        if not ok or not isinstance(data, dict):
            stats["blocked_or_refused"] += 1
            continue
        info = dict(data.get("info") or {})
        version = str(info.get("version") or "").strip()
        summary = sanitize_plain_prose(str(info.get("summary") or ""), grid.get_int("max_short_chars"))
        req_py = str(info.get("requires_python") or "").strip()
        desc = str(info.get("description") or "")
        snippet, snippet_lang = extract_first_safe_code_snippet(desc, grid.get_int("max_snippet_chars"))
        text = f"PyPI package {name} version {version}. {summary}. Requires Python {req_py}."
        candidate: dict[str, Any] = {
            "title": f"{name} {version} Python package release",
            "short": sanitize_plain_prose(f"Python package {name} {version}: {summary}", grid.get_int("max_short_chars")),
            "text": text,
            "link": json_url,
            "kind": "tool",
            "topic": str(pkg.get("topic", "python-packages")),
            "level": grid.get_int("default_submission_level"),
            "at": today,
            "categories": ["development", "tools", "python"],
            "labels": [name.lower(), "pypi", "python", "package"],
            "asked_as": [
                f"what is the latest {name} Python version and requirement",
                f"how to install and use {name} in Python",
            ],
            "attributes": {
                "package": name,
                "version": version,
                "package_manager": "pypi",
                "page_checked": today,
            },
        }
        if snippet:
            candidate["example"] = snippet
            candidate["example_lang"] = snippet_lang or "python"
        _evaluate_and_submit_candidate(
            lane_id, candidate, res.plain_text, res.sha256, res.host, ttl_sec,
            grid, ledger, evaluator, dispatcher, stats,
        )
    return stats


def _analyze_source_exemplar(raw_text: str, tracked_symbols: list[str], max_symbols: int) -> dict[str, Any]:
    lines = raw_text.splitlines()
    found = [sym for sym in tracked_symbols if sym in raw_text][:max_symbols]
    ext_assets = EXTERNAL_ASSET_RE.findall(raw_text)
    return {
        "lines_of_code": len(lines),
        "file_bytes": len(raw_text.encode("utf-8", "replace")),
        "symbols": found,
        "zero_external_assets": len(ext_assets) == 0,
    }


def run_spdx_exemplar_miner_stream(
    lane_id: str,
    lane_cfg: dict[str, Any],
    grid: NodeGrid,
    ledger: StateLedger,
    http: PoliteHttpClient,
    evaluator: LocalBitEvaluator,
    dispatcher: IntelDispatcher,
) -> dict[str, Any]:
    """Stream handler mining large iterated SPDX-licensed code exemplars and raw API modules."""
    stats = _new_stats()
    ttl_sec = ttl_seconds_for_tier(grid, str(lane_cfg.get("ttl_tier", "slow")))
    max_subs = grid.get_int("max_submissions_per_lane_run")
    allowed_spdx = set(grid.get("allowed_spdx_licences"))
    tracked_symbols = list(lane_cfg.get("tracked_symbols") or [])
    max_syms = grid.get_int("max_symbol_mentions")
    today = utc_now_iso()[: len("YYYY-MM-DD")]

    candidates_to_inspect: list[dict[str, Any]] = []
    for known in list(lane_cfg.get("curated_known_repositories") or []):
        candidates_to_inspect.append({
            "repo": str(known["repo"]),
            "path": str(known["path"]),
            "branch": str(known.get("branch", "main")),
            "topic": str(known.get("topic", "code-exemplars")),
            "categories": ["development", "graphics", "examples"],
            "labels": ["exemplar", "source-code", "reference", "open-source"],
            "curated": True,
        })

    per_query = grid.get_int("max_search_results_per_query")
    for qspec in list(lane_cfg.get("search_queries") or []):
        if len(candidates_to_inspect) >= max_subs + per_query:
            break
        q_encoded = urllib.parse.urlencode({"q": str(qspec["github_q"]), "per_page": per_query})
        ok, data, _res = http.fetch_json(f"https://api.github.com/search/code?{q_encoded}", use_github_auth=True, respect_robots=False)
        if not ok or not isinstance(data, dict):
            continue
        for item in list(data.get("items") or []):
            repo_obj = dict(item.get("repository") or {})
            full_name = str(repo_obj.get("full_name") or "")
            file_path = str(item.get("path") or "")
            html_url = str(item.get("html_url") or "")
            if not full_name or not file_path or "/blob/" not in html_url:
                continue
            branch = html_url.split("/blob/", 1)[1].split("/", 1)[0]
            candidates_to_inspect.append({
                "repo": full_name,
                "path": file_path,
                "branch": branch,
                "topic": str(qspec.get("topic", "code-exemplars")),
                "categories": list(qspec.get("categories") or ["development", "examples"]),
                "labels": list(qspec.get("labels") or ["exemplar", "open-source"]),
                "curated": False,
            })

    repo_licence_cache: dict[str, str] = {}
    min_lines = grid.get_int("min_exemplar_lines")

    for item in candidates_to_inspect:
        if stats["submitted"] >= max_subs:
            break
        repo = item["repo"]
        path = item["path"]
        branch = item["branch"]
        blob_url = f"https://github.com/{repo}/blob/{branch}/{path}"
        if ledger.get_source(blob_url):
            stats["skipped_unchanged"] += 1
            continue

        if repo not in repo_licence_cache:
            r_ok, r_meta, _r_res = http.fetch_json(f"https://api.github.com/repos/{repo}", use_github_auth=True, respect_robots=False)
            spdx = ""
            if r_ok and isinstance(r_meta, dict):
                lic_obj = r_meta.get("license") or {}
                if isinstance(lic_obj, dict):
                    spdx = str(lic_obj.get("spdx_id") or "")
            repo_licence_cache[repo] = spdx
        spdx_id = repo_licence_cache.get(repo, "")
        if spdx_id not in allowed_spdx:
            stats["blocked_or_refused"] += 1
            continue

        stats["scanned"] += 1
        res = http.fetch_url(blob_url, verify_checker_view=True, respect_robots=False)
        if not res.ok:
            stats["blocked_or_refused"] += 1
            continue

        analysis = _analyze_source_exemplar(res.raw_text, tracked_symbols, max_syms)
        if not item.get("curated") and analysis["lines_of_code"] < min_lines:
            stats["blocked_or_refused"] += 1
            continue

        fname = path.rsplit("/", 1)[-1]
        ext = fname.rsplit(".", 1)[-1].lower() if "." in fname else "text"
        sym_list = list(analysis["symbols"])
        sym_str = ", ".join(sym_list) if sym_list else fname
        split_names = [split_camel_symbol(s) for s in sym_list[: grid.get_int("max_asked_as_per_bit")]]
        raw_direct = github_blob_to_raw(blob_url)
        decl_matches = re.findall(
            r"\b(?:export\s+(?:class|function|const)|class|function|def|func)\s+([A-Za-z_][A-Za-z0-9_]*)",
            res.raw_text,
        )
        uniq_decls: list[str] = []
        for dname in decl_matches:
            if dname not in uniq_decls:
                uniq_decls.append(dname)
            if len(uniq_decls) >= max_syms:
                break
        decl_str = ", ".join(uniq_decls)
        import_matches = re.findall(r"from\s+['\"]([^'\"]+)['\"]", res.raw_text)
        uniq_imports: list[str] = []
        for imp in import_matches:
            clean_imp = imp.rsplit("/", 1)[-1]
            if clean_imp and clean_imp not in uniq_imports:
                uniq_imports.append(clean_imp)
            if len(uniq_imports) >= max_syms:
                break
        imp_str = ", ".join(uniq_imports)
        parts_text = [f"{path} in {repo} ({spdx_id})."]
        if sym_list:
            parts_text.append(f"Uses {sym_str}.")
        if decl_str:
            parts_text.append(f"Defines {decl_str}.")
        if imp_str:
            parts_text.append(f"Imports {imp_str}.")
        snippet_lines = [
            ln.rstrip()
            for ln in res.raw_text.splitlines()
            if ln.strip() and not SECRET_RE.search(ln) and "<" not in ln and ">" not in ln
        ]
        snippet_raw = "\n".join(snippet_lines)[: grid.get_int("max_snippet_chars")]
        text = " ".join(parts_text)
        candidate: dict[str, Any] = {
            "title": f"{fname} in {repo} ({spdx_id})",
            "short": sanitize_plain_prose(f"{spdx_id} source file {fname} in {repo}", grid.get_int("max_short_chars")),
            "text": text,
            "link": blob_url,
            "kind": "code",
            "topic": item["topic"],
            "level": grid.get_int("default_submission_level"),
            "at": today,
            "categories": item["categories"],
            "labels": item["labels"],
            "other_names": split_names,
            "asked_as": [
                f"working {spdx_id} source code example for {sym_str}",
                f"how to use {fname} from {repo}",
                f"reference implementation of {sym_str} in {ext}",
            ],
            "attributes": {
                "repository": repo,
                "licence": spdx_id,
                "lines_of_code": analysis["lines_of_code"],
                "file_bytes": analysis["file_bytes"],
                "raw_file": raw_direct,
                "raw_file_type": ext,
                "raw_file_lives": "linked",
                "zero_external_assets": analysis["zero_external_assets"],
                "page_checked": today,
            },
            "connections": [
                {"to": f"https://github.com/{repo}", "kind": "belongs_to", "why": f"Source module inside {repo}."}
            ],
        }
        if ext != "html" and snippet_raw:
            candidate["example"] = snippet_raw
            candidate["example_lang"] = "javascript" if ext in ("js", "mjs") else ext
        checklist = (
            f"Source: {blob_url}\n"
            f"Licence: {spdx_id}\n"
            f"Lines: {analysis['lines_of_code']}\n"
            f"Bytes: {analysis['file_bytes']}\n"
            f"ZeroExternalAssets: {analysis['zero_external_assets']}\n"
            f"DetectedSymbols: {', '.join(sym_list)}\n"
        )
        _evaluate_and_submit_candidate(
            lane_id, candidate, res.plain_text, res.sha256, res.host, ttl_sec,
            grid, ledger, evaluator, dispatcher, stats,
            artifact_name=f"{fname}.manifest.txt",
            artifact_body=checklist,
        )
    return stats


def run_open_catalog_and_reference_stream(
    lane_id: str,
    lane_cfg: dict[str, Any],
    grid: NodeGrid,
    ledger: StateLedger,
    http: PoliteHttpClient,
    evaluator: LocalBitEvaluator,
    dispatcher: IntelDispatcher,
) -> dict[str, Any]:
    """Stream handler for CC0 asset catalogs and empirical public reference APIs."""
    stats = _new_stats()
    ttl_sec = ttl_seconds_for_tier(grid, str(lane_cfg.get("ttl_tier", "slow")))
    max_subs = grid.get_int("max_submissions_per_lane_run")
    today = utc_now_iso()[: len("YYYY-MM-DD")]

    for src in list(lane_cfg.get("sources") or []):
        if stats["submitted"] >= max_subs:
            break
        adapter = str(src.get("adapter", ""))
        limit = int(src.get("max_items_per_scan", max_subs))

        if adapter == "polyhaven_api":
            ok, catalog, _res = http.fetch_json(str(src["list_url"]), respect_robots=False)
            if not ok or not isinstance(catalog, dict):
                stats["blocked_or_refused"] += 1
                continue
            ranked = sorted(
                catalog.items(),
                key=lambda kv: int(kv[1].get("download_count", 0)) if isinstance(kv[1], dict) else 0,
                reverse=True,
            )
            checked_count = 0
            for slug, _meta in ranked:
                if stats["submitted"] >= max_subs or checked_count >= limit:
                    break
                info_url = str(src["info_url_template"]).format(slug=urllib.parse.quote(str(slug)))
                if ledger.get_source(info_url):
                    stats["skipped_unchanged"] += 1
                    continue
                checked_count += 1
                stats["scanned"] += 1
                i_ok, info, i_res = http.fetch_json(info_url, respect_robots=False)
                if not i_ok or not isinstance(info, dict):
                    stats["blocked_or_refused"] += 1
                    continue
                name = str(info.get("name") or slug)
                cats = ", ".join(str(c) for c in list(info.get("categories") or []))
                tags = ", ".join(str(t) for t in list(info.get("tags") or [])[: grid.get_int("max_labels_on_submit")])
                dls = int(info.get("download_count", 0) or 0)
                max_res = info.get("max_resolution")
                res_str = f"{max_res[0]}x{max_res[1]}" if isinstance(max_res, list) and len(max_res) > 1 else ""
                asset_type = str(src.get("asset_type", "assets"))
                text = f"Poly Haven CC0 {asset_type} asset {name} ({slug}). Categories: {cats}. Tags: {tags}. Downloads: {dls}."
                if res_str:
                    text = f"{text} Max resolution {res_str}."
                candidate = {
                    "title": f"Poly Haven CC0 {name} ({slug})",
                    "short": sanitize_plain_prose(f"CC0 {asset_type} asset {name} ({cats})", grid.get_int("max_short_chars")),
                    "text": text,
                    "link": info_url,
                    "kind": str(src.get("kind", "asset")),
                    "topic": str(src.get("topic", "cc0-assets")),
                    "level": grid.get_int("default_submission_level"),
                    "at": today,
                    "categories": list(src.get("categories") or ["graphics", "assets"]),
                    "labels": list(src.get("labels") or ["cc0", "polyhaven"]),
                    "asked_as": [
                        f"free CC0 {asset_type} asset {name} for 3D rendering",
                        f"Poly Haven {slug} resolution categories and tags",
                    ],
                    "attributes": {
                        "licence": "CC0-1.0",
                        "free": True,
                        "publisher": "Poly Haven",
                        "asset_slug": str(slug),
                        "page_checked": today,
                    },
                }
                _evaluate_and_submit_candidate(
                    lane_id, candidate, i_res.plain_text, i_res.sha256, i_res.host, ttl_sec,
                    grid, ledger, evaluator, dispatcher, stats,
                )

        elif adapter == "usgs_earthquake_geojson":
            ok, feed, _res = http.fetch_json(str(src["url"]), respect_robots=False)
            if not ok or not isinstance(feed, dict):
                stats["blocked_or_refused"] += 1
                continue
            feats = list(feed.get("features") or [])[:limit]
            for feat in feats:
                if stats["submitted"] >= max_subs:
                    break
                props = dict(feat.get("properties") or {})
                detail_url = str(props.get("detail") or "").strip()
                if not detail_url:
                    continue
                if ledger.get_source(detail_url):
                    stats["skipped_unchanged"] += 1
                    continue
                stats["scanned"] += 1
                d_ok, _d_json, d_res = http.fetch_json(detail_url, respect_robots=False)
                if not d_ok:
                    stats["blocked_or_refused"] += 1
                    continue
                place = str(props.get("place") or "")
                mag = props.get("mag")
                mag_type = str(props.get("magType") or "")
                ev_code = str(props.get("code") or "")
                status_val = str(props.get("status") or "")
                text = f"USGS recorded seismic event {ev_code} near {place}. Magnitude {mag} {mag_type}. Status {status_val}."
                candidate = {
                    "title": f"USGS seismic measurement {ev_code} {place}",
                    "short": sanitize_plain_prose(f"USGS magnitude {mag} {mag_type} event near {place}", grid.get_int("max_short_chars")),
                    "text": text,
                    "link": detail_url,
                    "kind": str(src.get("kind", "measurement")),
                    "topic": str(src.get("topic", "geophysical-simulation-data")),
                    "level": grid.get_int("default_submission_level"),
                    "at": today,
                    "categories": list(src.get("categories") or ["science", "simulation", "data"]),
                    "labels": list(src.get("labels") or ["usgs", "seismic", "simulation"]),
                    "asked_as": [
                        f"USGS seismic magnitude data for {place} {ev_code}",
                        f"empirical earthquake simulation record {ev_code}",
                    ],
                    "attributes": {
                        "publisher": "USGS",
                        "units": mag_type or "magnitude",
                        "status": status_val,
                        "page_checked": today,
                    },
                }
                _evaluate_and_submit_candidate(
                    lane_id, candidate, d_res.plain_text, d_res.sha256, d_res.host, ttl_sec,
                    grid, ledger, evaluator, dispatcher, stats,
                )
    return stats


def run_existing_bit_enrichment_stream(
    lane_id: str,
    lane_cfg: dict[str, Any],
    grid: NodeGrid,
    ledger: StateLedger,
    http: PoliteHttpClient,
    evaluator: LocalBitEvaluator,
    dispatcher: IntelDispatcher,
) -> dict[str, Any]:
    """Stream handler enriching existing live bits with asked_as, synonyms, and exemplar metadata."""
    stats = _new_stats()
    max_enrich = grid.get_int("max_enrichments_per_lane_run")
    min_asked = grid.get_int("min_enrich_asked_as_threshold")
    seeds = list(lane_cfg.get("query_seeds") or [])
    for dseed in ledger.top_demand_seeds(grid.get_int("max_search_results_per_query")):
        seeds.append(str(dseed["topic_text"]))

    seen_bits: set[str] = set()
    for query in seeds:
        if stats["enriched"] >= max_enrich:
            break
        items = dispatcher.query_items(query)
        for item in items:
            if stats["enriched"] >= max_enrich:
                break
            bit_id = str(item.get("id") or "").strip()
            title = str(item.get("title") or "").strip()
            link = str(item.get("link") or "").strip()
            if not bit_id or bit_id in seen_bits or not title:
                continue
            seen_bits.add(bit_id)
            stats["scanned"] += 1

            attrs = dict(item.get("attributes") or item.get("attrs") or {})
            asked_existing = list(item.get("asked_as") or [])
            addition: dict[str, Any] = {}

            if len(asked_existing) < min_asked:
                topic_plain = str(item.get("topic") or query).replace("-", " ").strip()
                addition["asked_as"] = [
                    f"how to use {title}",
                    f"{title} reference for {topic_plain}",
                    f"verified details and source for {title}",
                ]

            camel_matches = re.findall(r"\b[A-Z][a-z]+[A-Z][A-Za-z0-9]*\b", title + " " + str(item.get("short") or ""))
            if camel_matches:
                addition["other_names"] = [split_camel_symbol(sym) for sym in camel_matches]

            if github_blob_to_raw(link) and "lines_of_code" not in attrs:
                res = http.fetch_url(link, verify_checker_view=True, respect_robots=False)
                if res.ok:
                    ext = link.rsplit(".", 1)[-1].lower() if "." in link.rsplit("/", 1)[-1] else "text"
                    addition["attributes"] = {
                        "lines_of_code": len(res.raw_text.splitlines()),
                        "file_bytes": len(res.raw_text.encode("utf-8", "replace")),
                        "raw_file": github_blob_to_raw(link),
                        "raw_file_type": ext,
                        "raw_file_lives": "linked",
                    }
                    addition["labels"] = ["exemplar", ext, "verified-source"]

            if not addition:
                stats["skipped_unchanged"] += 1
                continue

            clean_add = evaluator.sanitize_enrichment(bit_id, addition)
            ok, resp = dispatcher.submit_enrichment(lane_id, bit_id, clean_add)
            if ok:
                stats["enriched"] += 1
            elif resp.get("skipped") == "already_enriched":
                stats["skipped_unchanged"] += 1
            else:
                stats["blocked_or_refused"] += 1
    return stats


def run_demand_and_freshness_stream(
    lane_id: str,
    lane_cfg: dict[str, Any],
    grid: NodeGrid,
    ledger: StateLedger,
    http: PoliteHttpClient,
    evaluator: LocalBitEvaluator,
    dispatcher: IntelDispatcher,
) -> dict[str, Any]:
    """Stream handler harvesting /wanted.json + /todo.json demand, syncing /mine.json, and auditing freshness."""
    stats = _new_stats()
    endpoints = dict(lane_cfg.get("endpoints") or {})
    max_seeds = grid.get_int("max_demand_seeds_per_run")

    wanted_data = dispatcher.fetch_public_json_endpoint(str(endpoints.get("wanted", "/wanted.json")))
    for row in list(wanted_data.get("wanted") or [])[:max_seeds]:
        stats["scanned"] += 1
        topic = str(row.get("topic") or "").strip()
        if not topic:
            continue
        asked = int(row.get("asked", 0) or 0)
        bits_n = int(row.get("bits", 0) or 0)
        prio = float(asked + 1) / float(bits_n + 1)
        ledger.upsert_demand_seed(str(row.get("id") or sha256_text(topic)), "wanted", topic, prio, asked, bits_n)

    todo_data = dispatcher.fetch_public_json_endpoint(str(endpoints.get("todo", "/todo.json")))
    for row in list(todo_data.get("items") or [])[:max_seeds]:
        stats["scanned"] += 1
        title = str(row.get("title") or "").strip()
        tid = str(row.get("id") or "").strip()
        if not title or not tid:
            continue
        ledger.upsert_demand_seed(tid, "todo", title, 1.0, 1, 0)

    mine_data = dispatcher.fetch_mine()
    sync_counts = ledger.sync_remote_states(list(mine_data.get("bits") or []))

    due_rows = ledger.due_sources_for_audit(utc_epoch(), grid.get_int("freshness_audit_batch_size"))
    ttl_sec = ttl_seconds_for_tier(grid, "standard")
    for src in due_rows:
        url = str(src["url"])
        stats["scanned"] += 1
        res = http.fetch_url(url, verify_checker_view=True)
        if not res.ok:
            stats["blocked_or_refused"] += 1
            continue
        changed = res.sha256 != str(src.get("content_sha256") or "")
        if changed:
            stats["changed"] += 1
        else:
            stats["skipped_unchanged"] += 1
        ledger.upsert_source(
            url, str(src["lane_id"]), res.host, res.sha256,
            "" if changed else str(src.get("extracted_sha256") or ""),
            res.status,
            0.0 if changed else (utc_epoch() + ttl_sec),
            changed=changed,
        )

    stats["notes"] = json.dumps({"mine_sync": sync_counts, "due_audited": len(due_rows)})
    return stats


from .browser_investigator import run_browser_and_sitemap_stream
from .continuous_release_and_backup_stream import run_continuous_release_and_backup_stream
from .directory_catalog_spider import run_directory_and_catalog_stream
from .federated_investigator import run_federated_search_stream
from .fork_scout_stream import run_repository_fork_scout_stream
from .frontier_restore_and_readiness_stream import run_frontier_restore_and_readiness_stream
from .grid_autotuner import run_grid_autotuner_stream
from .harness_arena_stream import run_self_testing_harness_arena_stream
from .lateral_relation_spider import run_lateral_relation_explorer_stream
from .meta_governance_auditor import run_meta_governance_auditor_stream
from .meta_learning_factory_stream import run_meta_learning_factory_stream
from .persistent_investigator_watchdog_stream import run_persistent_investigator_watchdog_stream
from .rag_quality_benchmark_stream import run_live_search_and_rag_benchmark_stream
from .real_case_transcript_and_24industry_bench_stream import run_real_case_24industry_bench_stream
from .system_integrator import run_ecosystem_integrator_stream

STREAM_HANDLERS = {
    "static_page_diff_stream": run_static_page_diff_stream,
    "public_api_feed_stream": run_public_api_feed_stream,
    "ecosystem_release_stream": run_ecosystem_release_stream,
    "spdx_exemplar_miner_stream": run_spdx_exemplar_miner_stream,
    "open_catalog_and_reference_stream": run_open_catalog_and_reference_stream,
    "existing_bit_enrichment_stream": run_existing_bit_enrichment_stream,
    "demand_and_freshness_stream": run_demand_and_freshness_stream,
    "browser_and_sitemap_stream": run_browser_and_sitemap_stream,
    "federated_search_stream": run_federated_search_stream,
    "grid_autotuner_stream": run_grid_autotuner_stream,
    "ecosystem_integrator_stream": run_ecosystem_integrator_stream,
    "repository_fork_scout_stream": run_repository_fork_scout_stream,
    "directory_and_catalog_stream": run_directory_and_catalog_stream,
    "lateral_relation_explorer_stream": run_lateral_relation_explorer_stream,
    "meta_governance_auditor_stream": run_meta_governance_auditor_stream,
    "meta_learning_factory_stream": run_meta_learning_factory_stream,
    "continuous_release_and_backup_stream": run_continuous_release_and_backup_stream,
    "frontier_restore_and_readiness_stream": run_frontier_restore_and_readiness_stream,
    "self_testing_harness_arena_stream": run_self_testing_harness_arena_stream,
    "live_search_and_rag_benchmark_stream": run_live_search_and_rag_benchmark_stream,
    "persistent_investigator_watchdog_stream": run_persistent_investigator_watchdog_stream,
    "real_case_24industry_bench_stream": run_real_case_24industry_bench_stream,
}
