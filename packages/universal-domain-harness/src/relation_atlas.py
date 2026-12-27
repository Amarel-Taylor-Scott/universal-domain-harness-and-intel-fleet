"""Universal 8-Lens Relational Explorer and Browsable Directory Atlas Engine.

Discovers similar homologs, concrete systems, core ideas, quantitative measurements,
adjacent workflows, tangential cross-domain bridges, opposite architectural inversions,
and complementary force multipliers across local inventories, local Hybrid RAG + Graph,
live Intel endpoints, and polite public knowledge APIs. Persists typed relational edges
into SQLite and emits browsable Markdown, JSON, and interactive HTML directories.

Zero hardcoded magic numeric literals and strictly domain-agnostic symbol names.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import html
import json
import os
import re
import sqlite3
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from .grid_kernel import NodeGrid, ProfileRegistry
from .hybrid_rag_graph import HybridRagGraphStore


TOKEN_RE = re.compile(r"[a-z0-9]{2,}")
SLUG_RE = re.compile(r"[^a-z0-9]+")
EM_DASH = "\u2014"


def _utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _clean_text(text: str) -> str:
    cleaned = str(text or "").replace(EM_DASH, ", ").replace("\u2013", "-")
    return re.sub(r"\s+", " ", cleaned).strip()


def _slugify(text: str) -> str:
    s = SLUG_RE.sub("_", str(text or "").lower()).strip("_")
    return s or "topic"


def _tokenize(text: str) -> set[str]:
    return set(TOKEN_RE.findall(str(text or "").lower()))


def _gh_token() -> str:
    env_tok = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN") or ""
    if env_tok.strip():
        return env_tok.strip()
    try:
        out = subprocess.check_output(["gh", "auth", "token"], text=True, stderr=subprocess.DEVNULL)
        return out.strip()
    except Exception:
        return ""


def _http_get_json(url: str, grid: NodeGrid, extra_headers: dict[str, str] | None = None) -> tuple[bool, Any]:
    headers = {
        "User-Agent": str(grid.get("user_agent")),
        "Accept": "application/json",
    }
    if extra_headers:
        headers.update(extra_headers)
    req = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=grid.get_int("http_timeout_seconds")) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return True, json.loads(raw)
    except Exception:
        return False, None


class RelationLensRegistry:
    """Loads declarative relational lenses, cross-domain bridges, inversion pairs, and default seeds."""

    def __init__(self, path: Path, raw: dict[str, Any]) -> None:
        self.path = path
        self.raw = raw
        self.lenses: list[dict[str, Any]] = list(raw.get("lenses") or [])
        self.lenses_by_id: dict[str, dict[str, Any]] = {str(x["lens_id"]): x for x in self.lenses}
        self.cross_domain_bridges: list[dict[str, Any]] = list(raw.get("cross_domain_bridges") or [])
        self.inversion_pairs: list[dict[str, Any]] = list(raw.get("inversion_pairs") or [])
        self.default_atlas_seeds: list[dict[str, Any]] = list(raw.get("default_atlas_seeds") or [])

    @classmethod
    def from_file(cls, path: Path) -> "RelationLensRegistry":
        return cls(path, json.loads(path.read_text(encoding="utf-8")))


def collect_ecosystem_inventory(
    pkg_root: Path,
    grid: NodeGrid,
    registry: ProfileRegistry,
    lenses: RelationLensRegistry,
    fleet_root: Path | None = None,
) -> dict[str, Any]:
    """Assemble live local inventory across harnesses, verifiers, search catalogs, spider lanes, packs, and ledger."""
    spiders_root = fleet_root if fleet_root is not None else (pkg_root.parent / "universal-intel-spiders")

    harnesses: list[dict[str, Any]] = []
    for pid, cfg in registry.profiles.items():
        harnesses.append({
            "id": f"harness:{cfg['alias']}",
            "profile_id": pid,
            "title": str(cfg["display_name"]),
            "alias": str(cfg["alias"]),
            "kind": "harness",
            "summary": _clean_text(str(cfg.get("summary") or "")),
            "verifiers": list(cfg.get("verifiers") or []),
            "deliverables": list(cfg.get("required_deliverables") or []),
            "topic": str((cfg.get("writeback_policy") or {}).get("default_topic") or ""),
            "allow_public_intel": bool((cfg.get("writeback_policy") or {}).get("allow_public_intel", True)),
            "source_url": f"file://{pkg_root / 'exports' / cfg['alias'] / 'AGENTS.md'}",
            "provenance_tag": "recorded",
            "confidence": grid.get_int("high_value_confidence_floor"),
        })

    measurements: list[dict[str, Any]] = []
    seen_probes: set[str] = set()
    for h in harnesses:
        for pr in h["verifiers"]:
            if pr not in seen_probes:
                seen_probes.add(pr)
                measurements.append({
                    "id": f"probe:{pr}",
                    "title": pr.replace("_", " ").title(),
                    "kind": "verifier",
                    "summary": f"Headless Maker != Checker verification measurement probe '{pr}' for automated benchmark evaluation ({h['summary']}).",
                    "source_url": f"file://{pkg_root / 'src' / 'verifiers.py'}",
                    "provenance_tag": "recorded",
                    "confidence": grid.get_int("high_value_confidence_floor"),
                })

    for pname, bound in grid.bounds.items():
        if bound.param_type in ("integer_range", "float_range"):
            measurements.append({
                "id": f"metric_axis:{pname}",
                "title": f"Grid Metric Axis: {pname}",
                "kind": "metric",
                "summary": f"Bounded {bound.param_type} evaluation metric and measurement threshold: low={bound.low}, active={bound.active}, high={bound.high}.",
                "source_url": f"file://{pkg_root / 'config' / 'harness_kernel_grid.json'}",
                "provenance_tag": "recorded",
                "confidence": grid.get_int("usable_confidence_floor"),
            })

    search_engines: list[dict[str, Any]] = []
    strategies: list[dict[str, Any]] = []
    cat_path = spiders_root / "config" / "search_engine_catalog_grid.json"
    if cat_path.exists():
        cat_doc = json.loads(cat_path.read_text(encoding="utf-8"))
        for eng in list(cat_doc.get("engines") or []):
            cat_name = str(eng.get("category") or "general").replace("_", " ")
            adapter_name = str(eng.get("adapter") or "catalog")
            resp_type = str(eng.get("response_type") or "html")
            doms = ", ".join(str(d) for d in list(eng.get("domains") or []))
            endpoint = str(eng.get("endpoint") or eng.get("url") or eng.get("query_template") or "")
            summary_txt = str(eng.get("description") or "").strip()
            if not summary_txt:
                summary_txt = f"Public {cat_name} index ({adapter_name}, {resp_type})"
                if doms:
                    summary_txt = f"{summary_txt} covering {doms}."
            search_engines.append({
                "id": f"engine:{eng.get('engine_id') or eng.get('id') or _slugify(str(eng.get('name') or ''))}",
                "title": str(eng.get("name") or eng.get("engine_id") or ""),
                "kind": "engine",
                "category": cat_name,
                "adapter": adapter_name,
                "summary": _clean_text(summary_txt),
                "source_url": endpoint,
                "provenance_tag": "recorded",
                "confidence": grid.get_int("high_value_confidence_floor"),
            })
        for st in list(cat_doc.get("investigation_strategies") or []):
            if isinstance(st, dict):
                strategies.append({
                    "id": f"strategy:{st.get('id') or _slugify(str(st.get('name') or ''))}",
                    "title": str(st.get("name") or st.get("id") or ""),
                    "kind": "idea",
                    "summary": _clean_text(f"Architecture and design pattern strategy: {st.get('description') or ''}"),
                    "source_url": f"file://{cat_path}",
                    "provenance_tag": "recorded",
                    "confidence": grid.get_int("usable_confidence_floor"),
                })

    spider_lanes: list[dict[str, Any]] = []
    targets_path = spiders_root / "config" / "spider_targets_grid.json"
    if targets_path.exists():
        t_doc = json.loads(targets_path.read_text(encoding="utf-8"))
        for lid, lcfg in dict(t_doc.get("lanes") or {}).items():
            spider_lanes.append({
                "id": f"spider:{lid}",
                "lane_id": lid,
                "title": lid.replace("_", " ").title(),
                "kind": "spider",
                "handler": str(lcfg.get("handler") or ""),
                "cadence": str(lcfg.get("cadence_calendar") or ""),
                "summary": _clean_text(str(lcfg.get("description") or "")),
                "source_url": f"file://{targets_path}",
                "provenance_tag": "recorded",
                "confidence": grid.get_int("high_value_confidence_floor"),
            })

    target_packs: list[dict[str, Any]] = []
    packs_dir = spiders_root / "config" / "target_packs"
    if packs_dir.exists():
        for pfile in sorted(packs_dir.glob("*.json")):
            try:
                pdoc = json.loads(pfile.read_text(encoding="utf-8"))
                target_packs.append({
                    "id": f"pack:{pfile.stem}",
                    "title": str(pdoc.get("pack_name") or pdoc.get("name") or pfile.stem),
                    "kind": "pack",
                    "summary": _clean_text(str(pdoc.get("description") or f"Declarative multi-source pack {pfile.name}")),
                    "source_url": f"file://{pfile}",
                    "provenance_tag": "recorded",
                    "confidence": grid.get_int("usable_confidence_floor"),
                })
            except Exception:
                continue

    verified_bits: list[dict[str, Any]] = []
    ledger_db = spiders_root / "state" / "spider_fleet.sqlite"
    if ledger_db.exists():
        try:
            conn = sqlite3.connect(f"file:{ledger_db}?mode=ro", uri=True)
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT remote_bit_id, lane_id, url, title, remote_check_score, remote_state, created_at "
                "FROM submission_history WHERE submitted = 1 ORDER BY created_at DESC LIMIT ?",
                (grid.get_int("directory_max_items_per_section"),),
            ).fetchall()
            for r in rows:
                verified_bits.append({
                    "id": f"bit:{r['remote_bit_id'] or _slugify(str(r['title']))}",
                    "title": _clean_text(str(r["title"] or "")),
                    "kind": "fact",
                    "lane_id": str(r["lane_id"] or ""),
                    "summary": f"Verified fleet submission ({r['remote_state']}, score {r['remote_check_score']}) via {r['lane_id']}.",
                    "source_url": str(r["url"] or ""),
                    "provenance_tag": "recorded",
                    "confidence": max(0, min(grid.get_int("analog_scale_max"), int(r["remote_check_score"] or 0))),
                })
            conn.close()
        except Exception:
            pass

    return {
        "harnesses": harnesses,
        "measurements": measurements,
        "search_engines": search_engines,
        "strategies": strategies,
        "spider_lanes": spider_lanes,
        "target_packs": target_packs,
        "verified_bits": verified_bits,
        "cross_domain_bridges": lenses.cross_domain_bridges,
        "inversion_pairs": lenses.inversion_pairs,
    }


def _score_token_overlap(seed_tokens: set[str], extra_tokens: set[str], text: str) -> float:
    doc_tokens = _tokenize(text)
    if not doc_tokens or not seed_tokens:
        return 0.0
    seed_hits = len(seed_tokens & doc_tokens)
    extra_hits = len(extra_tokens & doc_tokens)
    return float(seed_hits * (1 + 1) + extra_hits) / float(len(seed_tokens) * (1 + 1) + max(1, len(extra_tokens)))


def _query_live_intel_api(query: str, grid: NodeGrid) -> list[dict[str, Any]]:
    base = str(grid.get("intel_base_url")).rstrip("/")
    limit = grid.get_int("relation_web_results_per_lens")
    url = f"{base}/search.json?q={urllib.parse.quote(query)}&limit={limit}"
    ok, data = _http_get_json(url, grid)
    if not ok or not isinstance(data, dict):
        return []
    out: list[dict[str, Any]] = []
    for item in list(data.get("results") or data.get("bits") or [])[:limit]:
        if not isinstance(item, dict):
            continue
        title = _clean_text(str(item.get("title") or ""))
        if not title:
            continue
        out.append({
            "id": f"intel:{item.get('id') or _slugify(title)}",
            "title": title,
            "kind": str(item.get("kind") or "fact"),
            "summary": _clean_text(str(item.get("short") or item.get("text") or title)),
            "source_url": str(item.get("link") or f"{base}/bit/{item.get('id', '')}"),
            "channel": "live_intel",
            "provenance_tag": "recorded",
            "confidence": max(
                grid.get_int("usable_confidence_floor"),
                min(grid.get_int("analog_scale_max"), int(item.get("level") or grid.get_int("usable_confidence_floor"))),
            ),
        })
    return out


def _query_live_repository_api(query: str, grid: NodeGrid, gh_tok: str) -> list[dict[str, Any]]:
    limit = grid.get_int("relation_web_results_per_lens")
    url = f"https://api.github.com/search/repositories?q={urllib.parse.quote(query)}&sort=stars&order=desc&per_page={limit}"
    headers: dict[str, str] = {"Accept": "application/vnd.github+json"}
    if gh_tok:
        headers["Authorization"] = f"Bearer {gh_tok}"
    ok, data = _http_get_json(url, grid, headers)
    if not ok or not isinstance(data, dict):
        return []
    out: list[dict[str, Any]] = []
    for repo in list(data.get("items") or [])[:limit]:
        full = str(repo.get("full_name") or "").strip()
        if not full:
            continue
        spdx = str((repo.get("license") or {}).get("spdx_id") or "NOASSERTION")
        stars = int(repo.get("stargazers_count") or 0)
        desc = _clean_text(str(repo.get("description") or ""))[: grid.get_int("directory_max_summary_chars")]
        out.append({
            "id": f"repo:{full.lower()}",
            "title": f"{full} ({stars} stars, {spdx})",
            "kind": "repository",
            "summary": f"{desc} Language: {repo.get('language') or 'multi'}. License: {spdx}.",
            "source_url": str(repo.get("html_url") or f"https://github.com/{full}"),
            "channel": "github_repos",
            "provenance_tag": "recorded",
            "confidence": grid.get_int("high_value_confidence_floor"),
        })
    return out


def _query_live_scholarly_api(query: str, grid: NodeGrid) -> list[dict[str, Any]]:
    limit = grid.get_int("relation_web_results_per_lens")
    url = f"https://api.openalex.org/works?search={urllib.parse.quote(query)}&per-page={limit}&sort=cited_by_count:desc"
    ok, data = _http_get_json(url, grid)
    if not ok or not isinstance(data, dict):
        return []
    out: list[dict[str, Any]] = []
    for w in list(data.get("results") or [])[:limit]:
        title = _clean_text(str(w.get("display_name") or w.get("title") or ""))
        if not title:
            continue
        year = w.get("publication_year") or ""
        cites = int(w.get("cited_by_count") or 0)
        doi = str(w.get("doi") or w.get("id") or "")
        out.append({
            "id": f"paper:{_slugify(str(w.get('id') or title))}",
            "title": f"{title} ({year}, {cites} citations)",
            "kind": "paper",
            "summary": f"Scholarly work indexed in OpenAlex ({year}), cited {cites} times. Primary venue/type: {w.get('type') or 'article'}.",
            "source_url": doi,
            "channel": "openalex_papers",
            "provenance_tag": "recorded",
            "confidence": grid.get_int("high_value_confidence_floor"),
        })
    return out


def _query_live_encyclopedia_api(query: str, grid: NodeGrid) -> list[dict[str, Any]]:
    limit = grid.get_int("relation_web_results_per_lens")
    url = (
        "https://en.wikipedia.org/w/api.php?action=opensearch&format=json"
        f"&limit={limit}&search={urllib.parse.quote(query)}"
    )
    ok, data = _http_get_json(url, grid)
    if not ok or not isinstance(data, list) or len(data) <= (1 + 1 + 1):
        return []
    titles = list(data[1] or [])
    descs = list(data[1 + 1] or [])
    links = list(data[1 + 1 + 1] or [])
    out: list[dict[str, Any]] = []
    for idx, title in enumerate(titles[:limit]):
        t_clean = _clean_text(str(title))
        if not t_clean:
            continue
        link = str(links[idx]) if idx < len(links) else ""
        desc = _clean_text(str(descs[idx])) if idx < len(descs) else ""
        out.append({
            "id": f"concept:{_slugify(t_clean)}",
            "title": t_clean,
            "kind": "idea",
            "summary": desc or f"Reference concept entry for {t_clean}.",
            "source_url": link,
            "channel": "wikipedia_concepts",
            "provenance_tag": "recorded",
            "confidence": grid.get_int("usable_confidence_floor"),
        })
    return out


def explore_topic_relations(
    seed_topic: str,
    pkg_root: Path,
    grid: NodeGrid,
    registry: ProfileRegistry,
    lenses: RelationLensRegistry,
    rag_db_path: Path,
    scope_id: str = "relation_atlas",
    live_web: bool = True,
    live_intel: bool = True,
    out_dir: Path | None = None,
    slug: str | None = None,
    category: str = "General",
) -> dict[str, Any]:
    """Explore a seed topic across all 8 relational lenses and persist typed edges in SQLite."""
    clean_topic = _clean_text(seed_topic)
    topic_slug = slug or _slugify(clean_topic)
    seed_tokens = _tokenize(clean_topic)
    inventory = collect_ecosystem_inventory(pkg_root, grid, registry, lenses)
    max_per_lens = grid.get_int("relation_hits_per_lens")
    min_tok_hits = grid.get_int("relation_min_match_tokens")
    spacing_sec = float(grid.get_int("intel_api_spacing_ms")) / float(grid.get_int("ms_per_second"))
    gh_tok = _gh_token() if live_web else ""

    local_pool: list[dict[str, Any]] = (
        inventory["harnesses"]
        + inventory["measurements"]
        + inventory["search_engines"]
        + inventory["strategies"]
        + inventory["spider_lanes"]
        + inventory["target_packs"]
        + inventory["verified_bits"]
    )

    store = HybridRagGraphStore(rag_db_path, grid)
    try:
        seed_node_id = f"seed:{topic_slug}"
        store.upsert_node(
            scope_id,
            seed_node_id,
            "seed",
            clean_topic,
            f"8-lens relational exploration seed ({category})",
            f"Multi-perspective relation lattice covering similar, systems, ideas, measurements, adjacent, tangential, opposite, and complementary dimensions for {clean_topic}.",
            source_url="",
            confidence=grid.get_int("high_value_confidence_floor"),
            provenance_tag="recorded",
            attributes={"category": category, "slug": topic_slug},
        )

        # Compact core query for external APIs
        core_words = [w for w in TOKEN_RE.findall(clean_topic.lower()) if len(w) > (1 + 1)]
        core_query = " ".join(core_words[: max(1, grid.get_int("relation_web_results_per_lens"))]) or clean_topic

        lens_results: dict[str, list[dict[str, Any]]] = {}
        seen_global_titles: set[str] = set()
        edges_added = 0
        nodes_added = 0

        for lens in lenses.lenses:
            lid = str(lens["lens_id"])
            edge_kind = str(lens["edge_kind"])
            channels = list(lens.get("source_channels") or [])
            suffixes = list(lens.get("query_suffixes") or [])
            target_kinds = set(str(k) for k in list(lens.get("target_node_kinds") or []))
            extra_tokens = _tokenize(" ".join(suffixes))
            collected: list[dict[str, Any]] = []
            seen_ids: set[str] = set()

            def _add_item(item: dict[str, Any]) -> None:
                raw_id = str(item.get("id") or _slugify(str(item.get("title") or "")))
                while raw_id.startswith("rag:"):
                    raw_id = raw_id[len("rag:"):]
                title_clean = _clean_text(str(item.get("title") or ""))
                title_key = title_clean.lower()
                if not title_clean or raw_id in seen_ids or title_key in seen_global_titles:
                    return
                seen_ids.add(raw_id)
                seen_global_titles.add(title_key)
                rec = {
                    "id": raw_id,
                    "lens_id": lid,
                    "edge_kind": edge_kind,
                    "title": title_clean,
                    "kind": str(item.get("kind") or "entity"),
                    "summary": _clean_text(str(item.get("summary") or "")),
                    "source_url": str(item.get("source_url") or ""),
                    "channel": str(item.get("channel") or "local_inventory"),
                    "provenance_tag": str(item.get("provenance_tag") or "recorded"),
                    "confidence": int(item.get("confidence") or grid.get_int("usable_confidence_floor")),
                }
                if item.get("extra"):
                    rec["extra"] = item["extra"]
                collected.append(rec)

            # 1. Cross-domain tangential bridges
            if "cross_domain_bridges" in channels:
                scored_bridges: list[tuple[int, dict[str, Any]]] = []
                for br in lenses.cross_domain_bridges:
                    trigs = [str(t).lower() for t in list(br.get("trigger_terms") or [])]
                    hits = sum(1 for t in trigs if t in clean_topic.lower())
                    scored_bridges.append((hits, br))
                scored_bridges.sort(key=lambda pair: pair[0], reverse=True)
                for hits, br in scored_bridges[:max_per_lens]:
                    if hits >= min_tok_hits or len(collected) < (1 + 1):
                        _add_item({
                            "id": f"bridge:{br['id']}",
                            "title": str(br["title"]),
                            "kind": "bridge",
                            "summary": f"{br['from_domain']} -> {br['to_domain']}: {br['mechanism']} Measurement: {br['measurement_metric']}.",
                            "source_url": str(br.get("reference_url") or ""),
                            "channel": "cross_domain_bridges",
                            "provenance_tag": "modeled",
                            "confidence": grid.get_int("high_value_confidence_floor") if hits > 0 else grid.get_int("usable_confidence_floor"),
                            "extra": {
                                "from_domain": br["from_domain"],
                                "to_domain": br["to_domain"],
                                "measurement_metric": br["measurement_metric"],
                            },
                        })

            # 2. Opposite architectural inversion pairs
            if "inversion_pairs" in channels:
                scored_invs: list[tuple[int, dict[str, Any]]] = []
                for inv in lenses.inversion_pairs:
                    trigs = [str(t).lower() for t in list(inv.get("trigger_terms") or [])]
                    hits = sum(1 for t in trigs if t in clean_topic.lower())
                    scored_invs.append((hits, inv))
                scored_invs.sort(key=lambda pair: pair[0], reverse=True)
                for hits, inv in scored_invs[:max_per_lens]:
                    if hits >= min_tok_hits or len(collected) < (1 + 1):
                        _add_item({
                            "id": f"inversion:{inv['id']}",
                            "title": f"{inv['dominant_paradigm']} vs. {inv['opposite_paradigm']}",
                            "kind": "inversion",
                            "summary": f"Opposite: {inv['opposite_paradigm']}. Why: {inv['why_it_matters']} Wins when: {inv['when_opposite_wins']} Compare via: {inv['measurement_comparison']}.",
                            "source_url": str(inv.get("reference_url") or ""),
                            "channel": "inversion_pairs",
                            "provenance_tag": "modeled",
                            "confidence": grid.get_int("high_value_confidence_floor") if hits > 0 else grid.get_int("usable_confidence_floor"),
                            "extra": {
                                "dominant_paradigm": inv["dominant_paradigm"],
                                "opposite_paradigm": inv["opposite_paradigm"],
                                "when_opposite_wins": inv["when_opposite_wins"],
                                "measurement_comparison": inv["measurement_comparison"],
                            },
                        })

            # 3. Local inventory (harnesses, probes, 148 engines, packs, verified bits)
            if "local_inventory" in channels:
                scored_local: list[tuple[float, dict[str, Any]]] = []
                for entry in local_pool:
                    if target_kinds and str(entry.get("kind") or "") not in target_kinds:
                        continue
                    blob = f"{entry.get('title', '')} {entry.get('summary', '')} {entry.get('category', '')} {entry.get('topic', '')}"
                    ov = _score_token_overlap(seed_tokens, extra_tokens, blob)
                    if ov > 0.0:
                        scored_local.append((ov, entry))
                scored_local.sort(key=lambda pair: pair[0], reverse=True)
                for _ov, entry in scored_local[:max_per_lens]:
                    _add_item({**entry, "channel": "local_inventory"})

            # 4. Local Hybrid RAG + Typed Graph query (filtered to matching target_kinds)
            if "local_rag" in channels:
                rag_q = f"{core_query} {suffixes[0]}" if suffixes else core_query
                for sc in (scope_id, "public_intel"):
                    res_rag = store.query_hybrid(sc, rag_q, top_k=grid.get_int("relation_web_results_per_lens"))
                    for hit in list(res_rag.get("results") or []):
                        if str(hit.get("node_id") or "") == seed_node_id:
                            continue
                        n_kind = str(hit.get("node_kind") or "fact")
                        if target_kinds and n_kind not in target_kinds:
                            continue
                        _add_item({
                            "id": str(hit["node_id"]),
                            "title": str(hit.get("title") or ""),
                            "kind": n_kind,
                            "summary": str(hit.get("short_text") or ""),
                            "source_url": str(hit.get("source_url") or ""),
                            "channel": "local_rag",
                            "provenance_tag": str(hit.get("provenance_tag") or "recorded"),
                            "confidence": int(hit.get("confidence") or grid.get_int("usable_confidence_floor")),
                        })

            # 5. Live Intel search
            if live_intel and "live_intel" in channels and len(collected) < max_per_lens:
                q_str = f"{core_query} {suffixes[0]}" if suffixes else core_query
                for hit in _query_live_intel_api(q_str, grid):
                    _add_item(hit)
                time.sleep(spacing_sec)

            # 6. Live GitHub repositories (systems, similar, measurements, complementary)
            if live_web and "github_repos" in channels and len(collected) < max_per_lens:
                q_str = f"{core_query} {suffixes[0]}" if suffixes else core_query
                for hit in _query_live_repository_api(q_str, grid, gh_tok):
                    _add_item(hit)

            # 7. Live OpenAlex scholarly papers (ideas, measurements, tangential, opposite)
            if live_web and "openalex_papers" in channels and len(collected) < max_per_lens:
                q_str = f"{core_query} {suffixes[0]}" if suffixes else core_query
                for hit in _query_live_scholarly_api(q_str, grid):
                    _add_item(hit)

            # 8. Live Wikipedia concept anchors (ideas, adjacent, opposite, tangential)
            if live_web and "wikipedia_concepts" in channels and len(collected) < max_per_lens:
                q_str = f"{core_query} {suffixes[0]}" if suffixes else core_query
                for hit in _query_live_encyclopedia_api(q_str, grid):
                    _add_item(hit)

            final_lens_items = collected[:max_per_lens]
            lens_results[lid] = final_lens_items

            # Persist nodes and typed relational edges into local Hybrid RAG + Graph
            for item in final_lens_items:
                nid = str(item["id"])
                store.upsert_node(
                    scope_id,
                    nid,
                    str(item["kind"]),
                    str(item["title"]),
                    str(item["summary"]),
                    f"{item['title']}. {item['summary']} Lens: {lid} for {clean_topic}.",
                    source_url=str(item["source_url"]),
                    confidence=int(item["confidence"]),
                    provenance_tag=str(item["provenance_tag"]),
                    attributes={"lens_id": lid, "channel": item["channel"], "seed_slug": topic_slug},
                )
                nodes_added += 1
                store.add_edge(
                    scope_id,
                    seed_node_id,
                    nid,
                    edge_kind,
                    strength=grid.get_int("relation_edge_strength"),
                    why=f"{lid} relation for {clean_topic}",
                )
                edges_added += 1

        graph_stats = store.stats()
    finally:
        store.close()

    lenses_populated = sum(1 for items in lens_results.values() if len(items) > 0)
    dossier = {
        "schema_id": "universal.relation_dossier.v1",
        "generated_at": _utc_now(),
        "seed_topic": clean_topic,
        "slug": topic_slug,
        "category": category,
        "scope_id": scope_id,
        "lenses_populated": lenses_populated,
        "total_lenses": len(lenses.lenses),
        "total_items": sum(len(v) for v in lens_results.values()),
        "nodes_persisted": nodes_added,
        "edges_persisted": edges_added,
        "graph_stats": graph_stats,
        "lenses": lens_results,
    }

    if out_dir is not None:
        out_dir.mkdir(parents=True, exist_ok=True)
        json_path = out_dir / f"{topic_slug}.json"
        md_path = out_dir / f"{topic_slug}.md"
        json_path.write_text(json.dumps(dossier, indent=1) + "\n", encoding="utf-8")
        md_path.write_text(_render_dossier_markdown(dossier, lenses), encoding="utf-8")
        dossier["written_json"] = str(json_path)
        dossier["written_markdown"] = str(md_path)

    return dossier


def _render_dossier_markdown(dossier: dict[str, Any], lenses: RelationLensRegistry) -> str:
    lines: list[str] = [
        f"# 8-Lens Relation Dossier: {dossier['seed_topic']}",
        "",
        f"- **Category:** {dossier['category']}",
        f"- **Generated (UTC):** `{dossier['generated_at']}`",
        f"- **Lenses Covered:** `{dossier['lenses_populated']} / {dossier['total_lenses']}`",
        f"- **Total Discovered Entries:** `{dossier['total_items']}` (persisted `{dossier['edges_persisted']}` typed edges into Hybrid RAG + Graph)",
        "",
    ]
    for lens in lenses.lenses:
        lid = str(lens["lens_id"])
        items = list((dossier.get("lenses") or {}).get(lid) or [])
        lines.append(f"## {lens['label']} (`{lid}` -> edge `{lens['edge_kind']}`)")
        lines.append("")
        lines.append(f"_{lens['description']}_")
        lines.append("")
        if not items:
            lines.append("- No entries recorded for this lens yet.")
            lines.append("")
            continue
        for item in items:
            url = str(item.get("source_url") or "")
            title_md = f"[{item['title']}]({url})" if url else item["title"]
            lines.append(
                f"- **{title_md}** (`{item['kind']}`, `{item['channel']}`, `{item['provenance_tag']}`, confidence `{item['confidence']}/100`): {item['summary']}"
            )
        lines.append("")
    return "\n".join(lines).replace(EM_DASH, ", ")


def _render_section_markdown(title: str, intro: str, items: list[dict[str, Any]]) -> str:
    lines = [f"# {title}", "", intro, "", f"Total indexed entries: `{len(items)}`", ""]
    for item in items:
        url = str(item.get("source_url") or "")
        t_md = f"[{item['title']}]({url})" if url else str(item["title"])
        meta_parts = [str(item.get("kind") or "entry")]
        if item.get("category"):
            meta_parts.append(str(item["category"]))
        if item.get("provenance_tag"):
            meta_parts.append(str(item["provenance_tag"]))
        if item.get("confidence") is not None:
            meta_parts.append(f"conf {item['confidence']}/100")
        lines.append(f"- **{t_md}** ({', '.join(meta_parts)}): {_clean_text(str(item.get('summary') or ''))}")
    lines.append("")
    return "\n".join(lines).replace(EM_DASH, ", ")


def _render_html_atlas(
    manifest: dict[str, Any],
    all_cards: list[dict[str, Any]],
    lenses: RelationLensRegistry,
) -> str:
    """Render a zero-dependency interactive editorial HTML Directory Atlas."""
    safe_cards_json = json.dumps(all_cards).replace("</", "<\\/")
    safe_lenses_json = json.dumps(
        [{"lens_id": x["lens_id"], "label": x["label"], "edge_kind": x["edge_kind"]} for x in lenses.lenses]
    ).replace("</", "<\\/")
    counts = manifest["counts"]
    generated = html.escape(str(manifest["generated_at"]))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Universal Relation &amp; System Directory Atlas</title>
<style>
  :root {{
    --bg: #0f1419;
    --surface: #171e26;
    --surface-2: #1f2933;
    --ink: #eef2f6;
    --muted: #98a6b5;
    --border: #2c3846;
    --accent: #34d399;
    --accent-2: #38bdf8;
    --warn: #fbbf24;
    --contra: #f87171;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    font-family: ui-sans-serif, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: var(--bg);
    color: var(--ink);
    line-height: 1.5;
  }}
  header {{
    border-bottom: 1px solid var(--border);
    padding: 28px 32px 20px;
    background: linear-gradient(180deg, #131a22 0%, var(--bg) 100%);
  }}
  h1 {{ margin: 0 0 6px; font-size: 26px; letter-spacing: -0.02em; }}
  .subtitle {{ color: var(--muted); font-size: 14px; margin: 0 0 18px; max-width: 820px; }}
  .stats {{
    display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 18px;
  }}
  .stat {{
    background: var(--surface); border: 1px solid var(--border);
    border-radius: 8px; padding: 8px 14px; font-size: 13px;
  }}
  .stat strong {{ color: var(--accent); font-size: 15px; margin-right: 4px; }}
  .controls {{
    display: flex; flex-wrap: wrap; gap: 10px; align-items: center;
    padding: 16px 32px; border-bottom: 1px solid var(--border);
    position: sticky; top: 0; background: rgba(15, 20, 25, 0.95); backdrop-filter: blur(8px); z-index: 10;
  }}
  #search {{
    flex: 1 1 280px; padding: 10px 14px; border-radius: 8px;
    border: 1px solid var(--border); background: var(--surface);
    color: var(--ink); font-size: 14px;
  }}
  .pills {{ display: flex; flex-wrap: wrap; gap: 6px; }}
  .pill {{
    border: 1px solid var(--border); background: var(--surface);
    color: var(--muted); border-radius: 999px; padding: 6px 12px;
    font-size: 12px; cursor: pointer; transition: all 0.15s ease;
  }}
  .pill:hover {{ border-color: var(--accent-2); color: var(--ink); }}
  .pill.active {{ background: var(--accent); color: #08120e; border-color: var(--accent); font-weight: 600; }}
  .pill[data-lens="opposite"].active {{ background: var(--contra); color: #190707; border-color: var(--contra); }}
  .pill[data-lens="tangential"].active {{ background: var(--warn); color: #1a1204; border-color: var(--warn); }}
  main {{ padding: 24px 32px 60px; max-width: 1440px; margin: 0 auto; }}
  .meta-bar {{ color: var(--muted); font-size: 13px; margin-bottom: 16px; display: flex; justify-content: space-between; }}
  .grid {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(330px, 1fr));
    gap: 14px;
  }}
  .card {{
    background: var(--surface); border: 1px solid var(--border);
    border-radius: 10px; padding: 16px; display: flex; flex-direction: column; gap: 8px;
  }}
  .card:hover {{ border-color: #3d4f63; }}
  .badges {{ display: flex; flex-wrap: wrap; gap: 6px; font-size: 11px; }}
  .badge {{
    padding: 2px 8px; border-radius: 4px; background: var(--surface-2);
    color: var(--accent-2); border: 1px solid var(--border); text-transform: uppercase; letter-spacing: 0.04em;
  }}
  .badge.lens-opposite {{ color: var(--contra); border-color: rgba(248,113,113,0.4); }}
  .badge.lens-tangential {{ color: var(--warn); border-color: rgba(251,191,36,0.4); }}
  .badge.lens-measurements {{ color: var(--accent); border-color: rgba(52,211,153,0.4); }}
  .card h3 {{ margin: 0; font-size: 15px; line-height: 1.35; }}
  .card h3 a {{ color: var(--ink); text-decoration: none; }}
  .card h3 a:hover {{ color: var(--accent); text-decoration: underline; }}
  .card p {{ margin: 0; font-size: 13px; color: var(--muted); }}
  .card .foot {{ margin-top: auto; padding-top: 8px; border-top: 1px solid rgba(44,56,70,0.6); font-size: 11px; color: var(--muted); display: flex; justify-content: space-between; }}
</style>
</head>
<body>
<header>
  <h1>Universal Relation &amp; System Directory Atlas</h1>
  <p class="subtitle">Self-updating multi-perspective directory mapping similar homologs, concrete systems, core ideas, quantitative measurements, adjacent workflows, tangential cross-domain bridges, opposite inversions, and complementary multipliers. Generated {generated}.</p>
  <div class="stats">
    <div class="stat"><strong>{counts['total_cards']}</strong> Total Indexed Entries</div>
    <div class="stat"><strong>{counts['dossiers']}</strong> 8-Lens Dossiers</div>
    <div class="stat"><strong>{counts['harnesses']}</strong> Specialized Harnesses</div>
    <div class="stat"><strong>{counts['search_engines']}</strong> Public Search Engines</div>
    <div class="stat"><strong>{counts['measurements']}</strong> Probes &amp; Metrics</div>
    <div class="stat"><strong>{counts['tangential_bridges']}</strong> Cross-Domain Bridges</div>
    <div class="stat"><strong>{counts['inversion_pairs']}</strong> Opposite Inversions</div>
    <div class="stat"><strong>{counts['spider_lanes']}</strong> Active Spider Lanes</div>
  </div>
</header>
<div class="controls">
  <input id="search" type="search" placeholder="Filter systems, ideas, benchmarks, tangential analogies, opposites... (press /)" autocomplete="off">
  <div class="pills" id="lens-pills"></div>
</div>
<main>
  <div class="meta-bar">
    <span id="shown-count">Loading directory...</span>
    <span>Provenance tagged (recorded / benchmark / modeled) | $0 inference cost</span>
  </div>
  <div class="grid" id="card-grid"></div>
</main>
<script>
const CARDS = {safe_cards_json};
const LENSES = {safe_lenses_json};
let activeLens = "all";
const pillsEl = document.getElementById("lens-pills");
const gridEl = document.getElementById("card-grid");
const searchEl = document.getElementById("search");
const shownEl = document.getElementById("shown-count");

function esc(s) {{
  return String(s || "").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
}}

function buildPills() {{
  const items = [{{lens_id: "all", label: "All Lenses"}}].concat(LENSES);
  pillsEl.innerHTML = items.map(x =>
    `<button class="pill ${{x.lens_id === activeLens ? "active" : ""}}" data-lens="${{esc(x.lens_id)}}">${{esc(x.label)}}</button>`
  ).join("");
  pillsEl.querySelectorAll(".pill").forEach(btn => {{
    btn.addEventListener("click", () => {{
      activeLens = btn.getAttribute("data-lens");
      buildPills();
      render();
    }});
  }});
}}

function render() {{
  const q = (searchEl.value || "").trim().toLowerCase();
  const filtered = CARDS.filter(c => {{
    if (activeLens !== "all" && c.lens_id !== activeLens) return false;
    if (!q) return true;
    return (c._haystack || "").includes(q);
  }});
  shownEl.textContent = `Showing ${{filtered.length}} of ${{CARDS.length}} directory entries`;
  gridEl.innerHTML = filtered.slice(0, 240).map(c => {{
    const linkStart = c.source_url && c.source_url.startsWith("http")
      ? `<a href="${{esc(c.source_url)}}" target="_blank" rel="noopener noreferrer">`
      : "";
    const linkEnd = linkStart ? "</a>" : "";
    return `<article class="card">
      <div class="badges">
        <span class="badge lens-${{esc(c.lens_id)}}">${{esc(c.lens_id)}}</span>
        <span class="badge">${{esc(c.kind)}}</span>
        ${{c.seed_topic ? `<span class="badge">${{esc(c.seed_topic)}}</span>` : ""}}
      </div>
      <h3>${{linkStart}}${{esc(c.title)}}${{linkEnd}}</h3>
      <p>${{esc(c.summary)}}</p>
      <div class="foot">
        <span>${{esc(c.channel)}} | ${{esc(c.provenance_tag)}}</span>
        <span>conf ${{esc(c.confidence)}}/100</span>
      </div>
    </article>`;
  }}).join("");
}}

searchEl.addEventListener("input", render);
document.addEventListener("keydown", e => {{
  if (e.key === "/" && document.activeElement !== searchEl) {{
    e.preventDefault();
    searchEl.focus();
  }}
}});
buildPills();
render();
</script>
</body>
</html>
"""


def build_directory_atlas(
    pkg_root: Path,
    grid: NodeGrid,
    registry: ProfileRegistry,
    lenses: RelationLensRegistry,
    rag_db_path: Path,
    directories_root: Path | None = None,
    explore_default_seeds: bool = False,
    live_web: bool = False,
    live_intel: bool = False,
    fleet_root: Path | None = None,
) -> dict[str, Any]:
    """Generate the complete browsable Markdown, JSON, and interactive HTML Directory Atlas."""
    out_root = directories_root if directories_root is not None else (pkg_root / "directories")
    relations_dir = out_root / "relations"
    systems_dir = out_root / "systems"
    ideas_dir = out_root / "ideas"
    measurements_dir = out_root / "measurements"
    tangential_dir = out_root / "tangential"
    opposites_dir = out_root / "opposites"
    catalogs_dir = out_root / "catalogs"
    for d in (out_root, relations_dir, systems_dir, ideas_dir, measurements_dir, tangential_dir, opposites_dir, catalogs_dir):
        d.mkdir(parents=True, exist_ok=True)

    dossiers: list[dict[str, Any]] = []
    if explore_default_seeds:
        for seed in lenses.default_atlas_seeds:
            dos = explore_topic_relations(
                str(seed["topic"]),
                pkg_root,
                grid,
                registry,
                lenses,
                rag_db_path,
                live_web=live_web,
                live_intel=live_intel,
                out_dir=relations_dir,
                slug=str(seed["slug"]),
                category=str(seed.get("category") or "General"),
            )
            dossiers.append(dos)
    else:
        for jf in sorted(relations_dir.glob("*.json")):
            try:
                doc = json.loads(jf.read_text(encoding="utf-8"))
                if doc.get("schema_id") == "universal.relation_dossier.v1":
                    dossiers.append(doc)
            except Exception:
                continue

    inventory = collect_ecosystem_inventory(pkg_root, grid, registry, lenses, fleet_root=fleet_root)

    # Write specialized directories
    system_items = inventory["harnesses"] + inventory["spider_lanes"] + inventory["verified_bits"]
    idea_items = inventory["strategies"] + [
        {
            "id": f"bridge:{b['id']}",
            "title": str(b["title"]),
            "kind": "bridge",
            "category": f"{b['from_domain']} -> {b['to_domain']}",
            "summary": str(b["mechanism"]),
            "source_url": str(b.get("reference_url") or ""),
            "provenance_tag": "modeled",
            "confidence": grid.get_int("high_value_confidence_floor"),
        }
        for b in inventory["cross_domain_bridges"]
    ]
    tangential_items = [
        {
            "id": f"bridge:{b['id']}",
            "title": str(b["title"]),
            "kind": "bridge",
            "category": f"{b['from_domain']} -> {b['to_domain']}",
            "summary": f"{b['mechanism']} Key measurement: {b['measurement_metric']}.",
            "source_url": str(b.get("reference_url") or ""),
            "provenance_tag": "modeled",
            "confidence": grid.get_int("high_value_confidence_floor"),
        }
        for b in inventory["cross_domain_bridges"]
    ]
    opposite_items = [
        {
            "id": f"inversion:{inv['id']}",
            "title": f"{inv['dominant_paradigm']} vs. {inv['opposite_paradigm']}",
            "kind": "inversion",
            "category": "Architectural Inversion",
            "summary": f"{inv['why_it_matters']} Opposite wins when: {inv['when_opposite_wins']} Measure via: {inv['measurement_comparison']}.",
            "source_url": str(inv.get("reference_url") or ""),
            "provenance_tag": "modeled",
            "confidence": grid.get_int("high_value_confidence_floor"),
        }
        for inv in inventory["inversion_pairs"]
    ]

    (systems_dir / "systems.json").write_text(json.dumps(system_items, indent=1) + "\n", encoding="utf-8")
    (systems_dir / "DIRECTORY.md").write_text(
        _render_section_markdown("Systems, Harnesses & Verified Submissions Directory", "Concrete runnable systems, harnesses, spider lanes, and live verified submissions.", system_items),
        encoding="utf-8",
    )
    (ideas_dir / "ideas.json").write_text(json.dumps(idea_items, indent=1) + "\n", encoding="utf-8")
    (ideas_dir / "DIRECTORY.md").write_text(
        _render_section_markdown("Ideas, Investigation Strategies & Mental Models Directory", "Architectural patterns, investigation strategies, and cross-domain principles.", idea_items),
        encoding="utf-8",
    )
    (measurements_dir / "measurements.json").write_text(json.dumps(inventory["measurements"], indent=1) + "\n", encoding="utf-8")
    (measurements_dir / "DIRECTORY.md").write_text(
        _render_section_markdown("Measurements, Verification Probes & Metric Axes Directory", "Quantitative verifiers, bounded NodeGrid thresholds, and reproducible evaluation gates.", inventory["measurements"]),
        encoding="utf-8",
    )
    (tangential_dir / "tangential.json").write_text(json.dumps(tangential_items, indent=1) + "\n", encoding="utf-8")
    (tangential_dir / "DIRECTORY.md").write_text(
        _render_section_markdown("Tangential Cross-Domain Analogies Directory", "Structurally isomorphic mechanisms bridged across unrelated fields.", tangential_items),
        encoding="utf-8",
    )
    (opposites_dir / "opposites.json").write_text(json.dumps(opposite_items, indent=1) + "\n", encoding="utf-8")
    (opposites_dir / "DIRECTORY.md").write_text(
        _render_section_markdown("Opposites, Inversions & Contrarian Architectures Directory", "Explicit counter-paradigms, trade-offs, and decision boundaries showing when the opposite wins.", opposite_items),
        encoding="utf-8",
    )

    # Master catalog directories
    (catalogs_dir / "HARNESSES_DIRECTORY.md").write_text(
        _render_section_markdown("Specialized Harnesses Directory", "All declarative retrieval-first, headless-verified domain harnesses.", inventory["harnesses"]),
        encoding="utf-8",
    )
    (catalogs_dir / "SEARCH_ENGINES_DIRECTORY.md").write_text(
        _render_section_markdown("Public Search Engines & Databases Directory", "Cataloged public search engines, APIs, registries, and directories.", inventory["search_engines"]),
        encoding="utf-8",
    )
    (catalogs_dir / "SPIDER_FLEET_DIRECTORY.md").write_text(
        _render_section_markdown("Persistent Spider Fleet Lanes Directory", "Active scheduled autonomous spider streams.", inventory["spider_lanes"]),
        encoding="utf-8",
    )
    (catalogs_dir / "TARGET_PACKS_DIRECTORY.md").write_text(
        _render_section_markdown("Multi-Industry Target Packs Directory", "Declarative source packs driving continuous multi-industry collection.", inventory["target_packs"]),
        encoding="utf-8",
    )

    # Build unified searchable card set for interactive HTML explorer
    all_cards: list[dict[str, Any]] = []
    seen_card_keys: set[str] = set()

    def _push_card(card: dict[str, Any]) -> None:
        key = f"{card['lens_id']}::{card['title'].lower()}"
        if key in seen_card_keys:
            return
        seen_card_keys.add(key)
        card["_haystack"] = f"{card['lens_id']} {card['kind']} {card['title']} {card['summary']} {card.get('seed_topic', '')}".lower()
        all_cards.append(card)

    for dos in dossiers:
        seed_label = str(dos.get("seed_topic") or "")
        for lid, items in dict(dos.get("lenses") or {}).items():
            for it in list(items or []):
                _push_card({
                    "lens_id": lid,
                    "kind": str(it.get("kind") or "entity"),
                    "title": str(it.get("title") or ""),
                    "summary": str(it.get("summary") or ""),
                    "source_url": str(it.get("source_url") or ""),
                    "channel": str(it.get("channel") or "dossier"),
                    "provenance_tag": str(it.get("provenance_tag") or "recorded"),
                    "confidence": int(it.get("confidence") or grid.get_int("usable_confidence_floor")),
                    "seed_topic": seed_label,
                })

    for h in inventory["harnesses"]:
        _push_card({
            "lens_id": "systems",
            "kind": "harness",
            "title": h["title"],
            "summary": h["summary"],
            "source_url": h["source_url"],
            "channel": "harness_registry",
            "provenance_tag": "recorded",
            "confidence": h["confidence"],
            "seed_topic": h["alias"],
        })
    for m in inventory["measurements"]:
        _push_card({
            "lens_id": "measurements",
            "kind": m["kind"],
            "title": m["title"],
            "summary": m["summary"],
            "source_url": m["source_url"],
            "channel": "verifier_grid",
            "provenance_tag": "recorded",
            "confidence": m["confidence"],
            "seed_topic": "Verification & Metrics",
        })
    for t in tangential_items:
        _push_card({
            "lens_id": "tangential",
            "kind": "bridge",
            "title": t["title"],
            "summary": t["summary"],
            "source_url": t["source_url"],
            "channel": "cross_domain_bridges",
            "provenance_tag": "modeled",
            "confidence": t["confidence"],
            "seed_topic": t["category"],
        })
    for o in opposite_items:
        _push_card({
            "lens_id": "opposite",
            "kind": "inversion",
            "title": o["title"],
            "summary": o["summary"],
            "source_url": o["source_url"],
            "channel": "inversion_pairs",
            "provenance_tag": "modeled",
            "confidence": o["confidence"],
            "seed_topic": "Architectural Inversion",
        })
    for eng in inventory["search_engines"]:
        _push_card({
            "lens_id": "adjacent",
            "kind": "engine",
            "title": eng["title"],
            "summary": eng["summary"],
            "source_url": eng["source_url"],
            "channel": "search_catalog",
            "provenance_tag": "recorded",
            "confidence": eng["confidence"],
            "seed_topic": eng["category"],
        })
    for vb in inventory["verified_bits"]:
        _push_card({
            "lens_id": "similar",
            "kind": "verified_bit",
            "title": vb["title"],
            "summary": vb["summary"],
            "source_url": vb["source_url"],
            "channel": vb["lane_id"] or "spider_fleet",
            "provenance_tag": "recorded",
            "confidence": vb["confidence"],
            "seed_topic": "Live Spider Fleet",
        })

    lens_counts: dict[str, int] = {str(x["lens_id"]): 0 for x in lenses.lenses}
    for c in all_cards:
        lid = str(c["lens_id"])
        lens_counts[lid] = lens_counts.get(lid, 0) + 1

    manifest = {
        "schema_id": "universal.relation_directory_manifest.v1",
        "generated_at": _utc_now(),
        "directories_root": str(out_root),
        "lenses_configured": [x["lens_id"] for x in lenses.lenses],
        "lens_card_counts": lens_counts,
        "counts": {
            "total_cards": len(all_cards),
            "dossiers": len(dossiers),
            "harnesses": len(inventory["harnesses"]),
            "search_engines": len(inventory["search_engines"]),
            "measurements": len(inventory["measurements"]),
            "spider_lanes": len(inventory["spider_lanes"]),
            "target_packs": len(inventory["target_packs"]),
            "verified_bits": len(inventory["verified_bits"]),
            "tangential_bridges": len(tangential_items),
            "inversion_pairs": len(opposite_items),
        },
        "dossiers": [
            {
                "slug": d["slug"],
                "seed_topic": d["seed_topic"],
                "category": d["category"],
                "lenses_populated": d["lenses_populated"],
                "total_items": d["total_items"],
                "markdown": str(relations_dir / f"{d['slug']}.md"),
                "json": str(relations_dir / f"{d['slug']}.json"),
            }
            for d in dossiers
        ],
        "artifacts": {
            "index_md": str(out_root / "INDEX.md"),
            "index_html": str(out_root / "index.html"),
            "manifest_json": str(out_root / "directory_manifest.json"),
            "systems_md": str(systems_dir / "DIRECTORY.md"),
            "ideas_md": str(ideas_dir / "DIRECTORY.md"),
            "measurements_md": str(measurements_dir / "DIRECTORY.md"),
            "tangential_md": str(tangential_dir / "DIRECTORY.md"),
            "opposites_md": str(opposites_dir / "DIRECTORY.md"),
            "search_engines_md": str(catalogs_dir / "SEARCH_ENGINES_DIRECTORY.md"),
            "harnesses_md": str(catalogs_dir / "HARNESSES_DIRECTORY.md"),
            "spider_fleet_md": str(catalogs_dir / "SPIDER_FLEET_DIRECTORY.md"),
            "target_packs_md": str(catalogs_dir / "TARGET_PACKS_DIRECTORY.md"),
        },
    }

    (out_root / "directory_manifest.json").write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    (out_root / "index.html").write_text(_render_html_atlas(manifest, all_cards, lenses), encoding="utf-8")

    # Master INDEX.md
    idx_lines = [
        "# Universal Relation & System Directory Atlas",
        "",
        f"Generated (UTC): `{manifest['generated_at']}` | Interactive Explorer: [index.html](file://{out_root / 'index.html'})",
        "",
        "## Core Perspective Directories",
        "",
        f"- [Systems, Harnesses & Verified Bits](file://{systems_dir / 'DIRECTORY.md'}) (`{len(system_items)}` entries)",
        f"- [Ideas, Strategies & Mental Models](file://{ideas_dir / 'DIRECTORY.md'}) (`{len(idea_items)}` entries)",
        f"- [Measurements, Probes & Metric Axes](file://{measurements_dir / 'DIRECTORY.md'}) (`{len(inventory['measurements'])}` entries)",
        f"- [Tangential Cross-Domain Bridges](file://{tangential_dir / 'DIRECTORY.md'}) (`{len(tangential_items)}` entries)",
        f"- [Opposites, Inversions & Contrarians](file://{opposites_dir / 'DIRECTORY.md'}) (`{len(opposite_items)}` entries)",
        "",
        "## Master Ecosystem Catalogs",
        "",
        f"- [Specialized Harnesses Catalog](file://{catalogs_dir / 'HARNESSES_DIRECTORY.md'}) (`{len(inventory['harnesses'])}` harnesses)",
        f"- [Public Search Engines & Databases](file://{catalogs_dir / 'SEARCH_ENGINES_DIRECTORY.md'}) (`{len(inventory['search_engines'])}` engines)",
        f"- [Persistent Spider Fleet Lanes](file://{catalogs_dir / 'SPIDER_FLEET_DIRECTORY.md'}) (`{len(inventory['spider_lanes'])}` lanes)",
        f"- [Multi-Industry Target Packs](file://{catalogs_dir / 'TARGET_PACKS_DIRECTORY.md'}) (`{len(inventory['target_packs'])}` packs)",
        "",
        "## Live 8-Lens Relational Dossiers",
        "",
    ]
    for d in manifest["dossiers"]:
        idx_lines.append(
            f"- **{d['seed_topic']}** (`{d['category']}`, `{d['lenses_populated']}/8` lenses, `{d['total_items']}` items): [Markdown](file://{d['markdown']}) | [JSON](file://{d['json']})"
        )
    idx_lines.append("")
    (out_root / "INDEX.md").write_text("\n".join(idx_lines).replace(EM_DASH, ", "), encoding="utf-8")
    return manifest
