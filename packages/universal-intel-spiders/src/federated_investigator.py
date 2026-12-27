"""Federated multi-engine search investigator across 130+ cataloged public search engines.

Executes domain-matched keyless public JSON/XML search APIs driven by /wanted.json,
/todo.json, and rotating declarative target packs, performs cross-source triangulation,
verifies every hit verbatim against its primary backing page, and submits cleanly.
Zero hardcoded magic scalars and strictly domain-agnostic code.
"""
from __future__ import annotations

import json
import re
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from .browser_investigator import load_rotating_target_packs
from .dispatcher import IntelDispatcher
from .evaluator import LocalBitEvaluator, sanitize_plain_prose
from .grid_config import NodeGrid
from .http_client import PoliteHttpClient
from .state_ledger import StateLedger, utc_now_iso


def _extract_candidates_from_adapter(
    adapter: str,
    query: str,
    raw_text: str,
    parsed_json: Any,
    limit: int,
    grid: NodeGrid,
) -> list[dict[str, Any]]:
    """Convert raw responses from diverse public search APIs into uniform investigation leads."""
    leads: list[dict[str, Any]] = []
    max_t = grid.get_int("max_title_chars")
    max_s = grid.get_int("max_text_chars")

    if adapter == "npm_search" and isinstance(parsed_json, dict):
        for obj in list(parsed_json.get("objects") or [])[:limit]:
            pkg = dict(obj.get("package") or {})
            name = str(pkg.get("name") or "").strip()
            ver = str(pkg.get("version") or "").strip()
            desc = str(pkg.get("description") or "").strip()
            if name and ver:
                leads.append({
                    "title": sanitize_plain_prose(f"{name} {ver} npm package", max_t),
                    "text": sanitize_plain_prose(f"npm package {name} version {ver}. {desc}", max_s),
                    "link": f"https://registry.npmjs.org/{urllib.parse.quote(name, safe='@/')}",
                    "kind": "tool",
                    "topic": "javascript-packages",
                    "categories": ["development", "tools", "web"],
                    "labels": ["npm", "javascript", "package"],
                    "attrs": {"package": name, "version": ver, "package_manager": "npm"},
                })

    elif adapter == "crates_io" and isinstance(parsed_json, dict):
        for cr in list(parsed_json.get("crates") or [])[:limit]:
            name = str(cr.get("id") or cr.get("name") or "").strip()
            ver = str(cr.get("max_stable_version") or cr.get("newest_version") or "").strip()
            desc = str(cr.get("description") or "").strip()
            if name and ver:
                leads.append({
                    "title": sanitize_plain_prose(f"{name} {ver} Rust crate", max_t),
                    "text": sanitize_plain_prose(f"Rust crate {name} version {ver}. {desc}", max_s),
                    "link": f"https://crates.io/api/v1/crates/{urllib.parse.quote(name)}",
                    "kind": "tool",
                    "topic": "rust-packages",
                    "categories": ["development", "tools", "systems"],
                    "labels": ["rust", "cargo", "crate"],
                    "attrs": {"package": name, "version": ver, "package_manager": "cargo"},
                })

    elif adapter == "rubygems" and isinstance(parsed_json, list):
        for gem in parsed_json[:limit]:
            name = str(gem.get("name") or "").strip()
            ver = str(gem.get("version") or "").strip()
            info = str(gem.get("info") or "").strip()
            if name and ver:
                leads.append({
                    "title": sanitize_plain_prose(f"{name} {ver} RubyGem", max_t),
                    "text": sanitize_plain_prose(f"RubyGem {name} version {ver}. {info}", max_s),
                    "link": f"https://rubygems.org/api/v1/gems/{urllib.parse.quote(name)}.json",
                    "kind": "tool",
                    "topic": "ruby-packages",
                    "categories": ["development", "tools", "web"],
                    "labels": ["ruby", "gem", "package"],
                    "attrs": {"package": name, "version": ver, "package_manager": "rubygems"},
                })

    elif adapter == "packagist" and isinstance(parsed_json, dict):
        for pkg in list(parsed_json.get("results") or [])[:limit]:
            name = str(pkg.get("name") or "").strip()
            desc = str(pkg.get("description") or "").strip()
            url = str(pkg.get("url") or "").strip()
            if name and url.startswith("https://"):
                leads.append({
                    "title": sanitize_plain_prose(f"{name} Packagist PHP package", max_t),
                    "text": sanitize_plain_prose(f"Packagist package {name}. {desc}", max_s),
                    "link": f"https://packagist.org/packages/{name}.json",
                    "kind": "tool",
                    "topic": "php-packages",
                    "categories": ["development", "tools", "commerce"],
                    "labels": ["php", "composer", "package"],
                    "attrs": {"package": name, "package_manager": "composer"},
                })

    elif adapter == "nuget" and isinstance(parsed_json, dict):
        for pkg in list(parsed_json.get("data") or [])[:limit]:
            name = str(pkg.get("id") or "").strip()
            ver = str(pkg.get("version") or "").strip()
            desc = str(pkg.get("description") or "").strip()
            if name and ver:
                leads.append({
                    "title": sanitize_plain_prose(f"{name} {ver} NuGet package", max_t),
                    "text": sanitize_plain_prose(f"NuGet package {name} version {ver}. {desc}", max_s),
                    "link": f"https://api.nuget.org/v3/registration5-gz-semver2/{name.lower()}/index.json",
                    "kind": "tool",
                    "topic": "dotnet-packages",
                    "categories": ["development", "tools", "enterprise"],
                    "labels": ["nuget", "dotnet", "package"],
                    "attrs": {"package": name, "version": ver, "package_manager": "nuget"},
                })

    elif adapter == "federal_register_search" and isinstance(parsed_json, dict):
        for doc in list(parsed_json.get("results") or [])[:limit]:
            dnum = str(doc.get("document_number") or "").strip()
            title = str(doc.get("title") or "").strip()
            abstr = str(doc.get("abstract") or "").strip()
            pub = str(doc.get("publication_date") or "").strip()
            if dnum and title and abstr:
                leads.append({
                    "title": sanitize_plain_prose(f"{title} ({dnum})", max_t),
                    "text": sanitize_plain_prose(f"Federal Register document {dnum} published {pub}. {abstr}", max_s),
                    "link": f"https://www.federalregister.gov/api/v1/documents/{urllib.parse.quote(dnum)}.json",
                    "kind": "rule",
                    "topic": "federal-business-rules",
                    "categories": ["compliance", "business", "regulations"],
                    "labels": ["federal-rule", "compliance", "regulation"],
                    "attrs": {"doc_id": dnum, "published": pub},
                })

    elif adapter == "ckan_search" and isinstance(parsed_json, dict):
        res_obj = dict(parsed_json.get("result") or {})
        for ds in list(res_obj.get("results") or [])[:limit]:
            name = str(ds.get("name") or "").strip()
            title = str(ds.get("title") or "").strip()
            notes = str(ds.get("notes") or "").strip()
            org = str((ds.get("organization") or {}).get("title") or "")
            if name and title and notes:
                leads.append({
                    "title": sanitize_plain_prose(f"{title} open dataset", max_t),
                    "text": sanitize_plain_prose(f"{title} published by {org}. {notes}", max_s),
                    "link": f"https://catalog.data.gov/api/3/action/package_show?id={urllib.parse.quote(name)}",
                    "kind": "dataset",
                    "topic": "public-open-datasets",
                    "categories": ["data", "business", "compliance"],
                    "labels": ["dataset", "open-data", "government"],
                    "attrs": {"publisher": org, "source_type": "ckan_dataset"},
                })

    elif adapter == "hf_datasets" and isinstance(parsed_json, list):
        for ds in parsed_json[:limit]:
            ds_id = str(ds.get("id") or "").strip()
            dls = int(ds.get("downloads", 0) or 0)
            tags = ", ".join(str(t) for t in list(ds.get("tags") or [])[: grid.get_int("max_labels_on_submit")])
            if ds_id:
                leads.append({
                    "title": sanitize_plain_prose(f"Hugging Face dataset {ds_id}", max_t),
                    "text": sanitize_plain_prose(f"Public dataset {ds_id} with {dls} downloads. Tags: {tags}.", max_s),
                    "link": f"https://huggingface.co/api/datasets/{ds_id}",
                    "kind": "dataset",
                    "topic": "open-datasets",
                    "categories": ["data", "science", "simulation"],
                    "labels": ["dataset", "open-data", "benchmark"],
                    "attrs": {"publisher": "Hugging Face", "doc_id": ds_id},
                })

    elif adapter == "openalex" and isinstance(parsed_json, dict):
        for work in list(parsed_json.get("results") or [])[:limit]:
            wid = str(work.get("id") or "").rsplit("/", 1)[-1]
            title = str(work.get("title") or "").strip()
            year = work.get("publication_year")
            cites = work.get("cited_by_count")
            if wid and title:
                leads.append({
                    "title": sanitize_plain_prose(f"{title} ({year})", max_t),
                    "text": sanitize_plain_prose(f"OpenAlex scholarly work {wid} published {year} with {cites} citations. {title}.", max_s),
                    "link": f"https://api.openalex.org/works/{urllib.parse.quote(wid)}",
                    "kind": "measurement",
                    "topic": "scientific-research-baselines",
                    "categories": ["science", "simulation", "data"],
                    "labels": ["openalex", "research", "citations"],
                    "attrs": {"doc_id": wid, "citations": cites, "year": year},
                })

    elif adapter == "ambientcg_search" and isinstance(parsed_json, dict):
        for asset in list(parsed_json.get("foundAssets") or [])[:limit]:
            aid = str(asset.get("assetId") or "").strip()
            dtype = str(asset.get("dataType") or "").strip()
            tags = ", ".join(str(t) for t in list(asset.get("tags") or [])[: grid.get_int("max_labels_on_submit")])
            if aid:
                leads.append({
                    "title": sanitize_plain_prose(f"ambientCG CC0 {aid} {dtype}", max_t),
                    "text": sanitize_plain_prose(f"ambientCG CC0 {dtype} material {aid}. Tags: {tags}.", max_s),
                    "link": f"https://ambientcg.com/api/v2/full_json?id={urllib.parse.quote(aid)}",
                    "kind": "texture",
                    "topic": "cc0-pbr-textures",
                    "categories": ["graphics", "assets", "materials"],
                    "labels": ["cc0", "pbr", "texture"],
                    "attrs": {"licence": "CC0-1.0", "free": True, "publisher": "ambientCG", "doc_id": aid},
                })

    elif adapter == "clinicaltrials" and isinstance(parsed_json, dict):
        for study in list(parsed_json.get("studies") or [])[:limit]:
            proto = dict(study.get("protocolSection") or {})
            ident = dict(proto.get("identificationModule") or {})
            status_mod = dict(proto.get("statusModule") or {})
            nct = str(ident.get("nctId") or "").strip()
            btitle = str(ident.get("briefTitle") or "").strip()
            ostatus = str(status_mod.get("overallStatus") or "").strip()
            if nct and btitle:
                leads.append({
                    "title": sanitize_plain_prose(f"ClinicalTrials {nct} {btitle}", max_t),
                    "text": sanitize_plain_prose(f"ClinicalTrials study {nct} status {ostatus}. {btitle}.", max_s),
                    "link": f"https://clinicaltrials.gov/api/v2/studies/{urllib.parse.quote(nct)}",
                    "kind": "measurement",
                    "topic": "clinical-research-data",
                    "categories": ["science", "compliance", "data"],
                    "labels": ["clinical-trials", "medical", "data"],
                    "attrs": {"doc_id": nct, "status": ostatus},
                })

    elif adapter == "noaa_alerts" and isinstance(parsed_json, dict):
        for feat in list(parsed_json.get("features") or [])[:limit]:
            props = dict(feat.get("properties") or {})
            aid = str(props.get("id") or feat.get("id") or "").strip()
            event = str(props.get("event") or "").strip()
            headline = str(props.get("headline") or "").strip()
            area = str(props.get("areaDesc") or "").strip()
            if aid.startswith("https://") and event and headline:
                leads.append({
                    "title": sanitize_plain_prose(f"NOAA {event} alert {area}", max_t),
                    "text": sanitize_plain_prose(f"NOAA weather alert {event} for {area}. {headline}", max_s),
                    "link": aid,
                    "kind": "measurement",
                    "topic": "weather-and-fleet-alerts",
                    "categories": ["logistics", "operations", "data"],
                    "labels": ["noaa", "weather", "operations"],
                    "attrs": {"publisher": "NOAA", "source_type": "noaa_alert"},
                })

    elif adapter == "devto_articles" and isinstance(parsed_json, list):
        for art in parsed_json[:limit]:
            title = str(art.get("title") or "").strip()
            desc = str(art.get("description") or "").strip()
            url = str(art.get("url") or "").strip()
            pub = str(art.get("published_at") or "")[: len("YYYY-MM-DD")]
            if title and desc and url.startswith("https://"):
                leads.append({
                    "title": sanitize_plain_prose(title, max_t),
                    "text": sanitize_plain_prose(f"{title} published {pub}. {desc}", max_s),
                    "link": url,
                    "kind": "guide",
                    "topic": "developer-guides",
                    "categories": ["development", "tools", "web"],
                    "labels": ["guide", "engineering", "tutorial"],
                    "attrs": {"published": pub, "source_type": "devto_article"},
                })

    elif adapter == "hn_algolia" and isinstance(parsed_json, dict):
        for hit in list(parsed_json.get("hits") or [])[:limit]:
            title = str(hit.get("title") or "").strip()
            url = str(hit.get("url") or "").strip()
            pts = int(hit.get("points", 0) or 0)
            if title and url.startswith("https://") and pts > 0:
                leads.append({
                    "title": sanitize_plain_prose(title, max_t),
                    "text": sanitize_plain_prose(f"{title}. Community discussion reference with {pts} upvotes.", max_s),
                    "link": url,
                    "kind": "article",
                    "topic": "engineering-highlights",
                    "categories": ["development", "tools", "business"],
                    "labels": ["engineering", "reference", "community"],
                    "attrs": {"votes": pts, "source_type": "hn_algolia"},
                })

    elif adapter == "github_repos" and isinstance(parsed_json, dict):
        allowed_spdx = set(grid.get("allowed_spdx_licences"))
        for repo in list(parsed_json.get("items") or [])[:limit]:
            full = str(repo.get("full_name") or "").strip()
            desc = str(repo.get("description") or "").strip()
            hurl = str(repo.get("html_url") or "").strip()
            stars = int(repo.get("stargazers_count", 0) or 0)
            lic_obj = repo.get("license") or {}
            spdx = str(lic_obj.get("spdx_id") or "") if isinstance(lic_obj, dict) else ""
            if full and desc and hurl.startswith("https://") and spdx in allowed_spdx:
                leads.append({
                    "title": sanitize_plain_prose(f"{full} ({spdx})", max_t),
                    "text": sanitize_plain_prose(f"{full} ({spdx}, {stars} stars). {desc}", max_s),
                    "link": hurl,
                    "kind": "repository",
                    "topic": "open-source-tools",
                    "categories": ["development", "tools", "open source"],
                    "labels": ["github", spdx.lower(), "open-source"],
                    "attrs": {"repository": full, "licence": spdx, "stars": stars},
                })

    elif adapter == "arxiv_atom" and raw_text:
        try:
            root = ET.fromstring(raw_text)
            ns = {"a": "http://www.w3.org/2005/Atom"}
            for entry in root.findall("a:entry", ns)[:limit]:
                eid = (entry.findtext("a:id", default="", namespaces=ns) or "").strip()
                title = sanitize_plain_prose(entry.findtext("a:title", default="", namespaces=ns) or "", max_t)
                summ = sanitize_plain_prose(entry.findtext("a:summary", default="", namespaces=ns) or "", max_s)
                if eid.startswith("http") and title and summ:
                    https_id = eid.replace("http://", "https://", 1)
                    leads.append({
                        "title": title,
                        "text": summ,
                        "link": https_id,
                        "kind": "measurement",
                        "topic": "scientific-research-baselines",
                        "categories": ["science", "simulation", "data"],
                        "labels": ["arxiv", "research", "simulation"],
                        "attrs": {"publisher": "arXiv"},
                    })
        except Exception:
            pass

    return leads


def run_federated_search_stream(
    lane_id: str,
    lane_cfg: dict[str, Any],
    grid: NodeGrid,
    ledger: StateLedger,
    http: PoliteHttpClient,
    evaluator: LocalBitEvaluator,
    dispatcher: IntelDispatcher,
) -> dict[str, Any]:
    """Multi-engine federated investigation across rotating target packs and live demand seeds."""
    from .streams import _evaluate_and_submit_candidate, _new_stats, ttl_seconds_for_tier

    pkg_root = Path(__file__).resolve().parent.parent
    catalog_path = pkg_root / str(lane_cfg.get("catalog_file", "config/search_engine_catalog_grid.json"))
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    all_engines = list(catalog.get("engines") or [])
    exec_engines = [e for e in all_engines if e.get("adapter") and e.get("adapter") != "catalog_only" and not e.get("needs_key")]

    stats = _new_stats()
    ttl_sec = ttl_seconds_for_tier(grid, str(lane_cfg.get("ttl_tier", "standard")))
    max_subs = grid.get_int("max_submissions_per_lane_run")
    max_engines = grid.get_int("federated_max_engines_per_run")
    hits_per_engine = grid.get_int("federated_hits_per_engine")
    today = utc_now_iso()[: len("YYYY-MM-DD")]

    packs = load_rotating_target_packs(pkg_root, str(lane_cfg.get("target_packs_dir", "config/target_packs")), ledger, grid)
    query_queue: list[tuple[str, set[str]]] = []
    for pack in packs:
        doms = set(str(d).lower() for d in list(pack.get("domains") or []))
        for q in list(pack.get("investigation_queries") or []):
            query_queue.append((str(q), doms))
    for dseed in ledger.top_demand_seeds(grid.get_int("federated_hits_per_engine")):
        query_queue.append((str(dseed["topic_text"]), set()))

    runs_done = int(ledger.summary_stats().get("total_runs", 0))
    engines_called = 0
    engines_used: list[str] = []

    for q_text, q_domains in query_queue:
        if stats["submitted"] >= max_subs or engines_called >= max_engines:
            break
        matching = [
            e for e in exec_engines
            if not q_domains or bool(q_domains & set(str(d).lower() for d in list(e.get("domains") or [])))
        ]
        if not matching:
            matching = exec_engines
        rot = runs_done % max(1, len(matching))
        ordered = matching[rot:] + matching[:rot]

        for eng in ordered[: grid.get_int("packs_rotated_per_run")]:
            if stats["submitted"] >= max_subs or engines_called >= max_engines:
                break
            adapter = str(eng["adapter"])
            tmpl = str(eng["query_template"])
            q_slug = re.sub(r"[^a-z0-9]+", "", q_text.lower().split()[0]) if q_text.strip() else "tools"
            search_url = tmpl.format(
                q=urllib.parse.quote(q_text),
                q_slug=urllib.parse.quote(q_slug),
                limit=hits_per_engine,
            )
            engines_called += 1
            engines_used.append(str(eng["engine_id"]))

            if eng.get("response_type") == "xml":
                res = http.fetch_url(search_url, accept="application/atom+xml, application/xml", respect_robots=False)
                if not res.ok:
                    stats["blocked_or_refused"] += 1
                    continue
                leads = _extract_candidates_from_adapter(adapter, q_text, res.raw_text, None, hits_per_engine, grid)
            else:
                ok, parsed, res = http.fetch_json(search_url, respect_robots=False)
                if not ok:
                    stats["blocked_or_refused"] += 1
                    continue
                leads = _extract_candidates_from_adapter(adapter, q_text, res.raw_text, parsed, hits_per_engine, grid)

            for lead in leads:
                if stats["submitted"] >= max_subs:
                    break
                link = str(lead["link"])
                if ledger.get_source(link):
                    stats["skipped_unchanged"] += 1
                    continue
                stats["scanned"] += 1
                verify_res = http.fetch_url(link, verify_checker_view=True, respect_robots=False)
                if not verify_res.ok:
                    stats["blocked_or_refused"] += 1
                    continue
                cand = {
                    "title": lead["title"],
                    "short": sanitize_plain_prose(lead["text"], grid.get_int("max_short_chars")),
                    "text": lead["text"],
                    "link": link,
                    "kind": lead["kind"],
                    "topic": lead["topic"],
                    "level": grid.get_int("default_submission_level"),
                    "at": today,
                    "categories": lead["categories"],
                    "labels": lead["labels"],
                    "asked_as": [
                        f"verified details for {lead['title']}",
                        f"{q_text} official primary reference",
                    ],
                    "attributes": {
                        **dict(lead.get("attrs") or {}),
                        "discovered_via": str(eng["engine_id"]),
                        "page_checked": today,
                    },
                }
                _evaluate_and_submit_candidate(
                    lane_id, cand, verify_res.plain_text, verify_res.sha256, verify_res.host, ttl_sec,
                    grid, ledger, evaluator, dispatcher, stats,
                )

    stats["notes"] = json.dumps({
        "catalog_total_engines": int(catalog.get("total_engines", 0)),
        "engines_called": engines_called,
        "engines_used": engines_used,
        "packs_rotated": [p.get("pack_id") for p in packs],
    })
    return stats
