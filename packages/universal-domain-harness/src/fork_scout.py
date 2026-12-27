"""Live open-source harness and active fork discovery engine with Hybrid RAG + Graph ingestion.

Searches public GitHub repositories and inspects their highest-signal active forks
(using authenticated gh CLI token in memory when available, never printed), checks
SPDX licenses and push recency, and writes structured fork dossiers + graph edges.
Zero hardcoded magic numbers and strictly domain-agnostic symbol names.
"""
from __future__ import annotations

import datetime as dt
import json
import subprocess
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from .grid_kernel import NodeGrid
from .hybrid_rag_graph import HybridRagGraphStore


def _utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _gh_token(timeout_s: int) -> str:
    try:
        proc = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, timeout=timeout_s, check=False)
        tok = proc.stdout.strip()
        return tok if proc.returncode == 0 and tok else ""
    except Exception:
        return ""


def _github_get_json(url: str, grid: NodeGrid, token: str) -> tuple[bool, Any]:
    headers = {
        "User-Agent": str(grid.get("user_agent")),
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=grid.get_int("http_timeout_seconds")) as resp:
            return True, json.loads(resp.read().decode("utf-8", "replace"))
    except Exception:
        return False, None


def scout_harnesses_and_forks(
    query: str,
    grid: NodeGrid,
    out_path: Path | None = None,
    rag_db_path: Path | None = None,
    scope_id: str = "harness_forks",
) -> dict[str, Any]:
    """Search public open-source harnesses and discover actively maintained or diverged forks."""
    timeout_s = grid.get_int("http_timeout_seconds")
    token = _gh_token(timeout_s)
    max_repos = grid.get_int("fork_scout_max_repos")
    max_forks = grid.get_int("fork_scout_max_forks_per_repo")
    min_stars = grid.get_int("fork_scout_min_stars")
    allowed_spdx = set(grid.get("allowed_spdx_licences"))

    q_url = f"https://api.github.com/search/repositories?{urllib.parse.urlencode({'q': query, 'sort': 'stars', 'order': 'desc', 'per_page': max_repos})}"
    ok, data = _github_get_json(q_url, grid, token)
    parents: list[dict[str, Any]] = []
    forks_discovered: list[dict[str, Any]] = []

    if ok and isinstance(data, dict):
        for repo in list(data.get("items") or []):
            full_name = str(repo.get("full_name") or "").strip()
            stars = int(repo.get("stargazers_count", 0) or 0)
            lic_obj = repo.get("license") or {}
            spdx = str(lic_obj.get("spdx_id") or "") if isinstance(lic_obj, dict) else ""
            if not full_name or stars < min_stars or bool(repo.get("archived")):
                continue
            parent_pushed = str(repo.get("pushed_at") or "")
            p_entry = {
                "full_name": full_name,
                "html_url": str(repo.get("html_url") or ""),
                "description": str(repo.get("description") or ""),
                "language": str(repo.get("language") or ""),
                "stars": stars,
                "forks_count": int(repo.get("forks_count", 0) or 0),
                "spdx_licence": spdx,
                "spdx_permissive": spdx in allowed_spdx,
                "pushed_at": parent_pushed,
                "provenance_tag": "recorded",
            }
            parents.append(p_entry)

            if p_entry["forks_count"] > 0:
                f_url = f"https://api.github.com/repos/{full_name}/forks?{urllib.parse.urlencode({'sort': 'stargazers', 'per_page': max_forks})}"
                f_ok, f_list = _github_get_json(f_url, grid, token)
                if f_ok and isinstance(f_list, list):
                    for fk in f_list:
                        fk_name = str(fk.get("full_name") or "").strip()
                        fk_pushed = str(fk.get("pushed_at") or "")
                        if not fk_name or bool(fk.get("archived")):
                            continue
                        fk_stars = int(fk.get("stargazers_count", 0) or 0)
                        diverged_newer = bool(fk_pushed and parent_pushed and fk_pushed > parent_pushed)
                        if fk_stars > 0 or diverged_newer:
                            forks_discovered.append({
                                "full_name": fk_name,
                                "parent_repo": full_name,
                                "html_url": str(fk.get("html_url") or ""),
                                "description": str(fk.get("description") or ""),
                                "language": str(fk.get("language") or ""),
                                "stars": fk_stars,
                                "spdx_licence": spdx,
                                "spdx_permissive": spdx in allowed_spdx,
                                "pushed_at": fk_pushed,
                                "pushed_after_parent": diverged_newer,
                                "provenance_tag": "recorded",
                            })

    report = {
        "schema_id": "universal.repository_fork_report.v1",
        "query": query,
        "scanned_at": _utc_now(),
        "parents_found": len(parents),
        "active_forks_found": len(forks_discovered),
        "parents": parents,
        "forks": forks_discovered,
    }

    if out_path is not None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
        report["report_path"] = str(out_path)

    if rag_db_path is not None and (parents or forks_discovered):
        store = HybridRagGraphStore(rag_db_path, grid)
        try:
            usable = grid.get_int("usable_confidence_floor")
            for p in parents:
                pid = "repo_" + p["full_name"].lower().replace("/", "_")
                store.upsert_node(
                    scope_id,
                    pid,
                    "repository",
                    f"{p['full_name']} ({p['spdx_licence'] or 'unknown'})",
                    p["description"] or p["full_name"],
                    f"{p['full_name']} ({p['language']}, {p['stars']} stars, {p['forks_count']} forks). {p['description']}",
                    source_url=p["html_url"],
                    confidence=usable,
                    provenance_tag="recorded",
                    attributes={"stars": p["stars"], "spdx": p["spdx_licence"], "forks_count": p["forks_count"]},
                )
            for fk in forks_discovered:
                fid = "fork_" + fk["full_name"].lower().replace("/", "_")
                parent_id = "repo_" + fk["parent_repo"].lower().replace("/", "_")
                store.upsert_node(
                    scope_id,
                    fid,
                    "repository_fork",
                    f"Fork {fk['full_name']} of {fk['parent_repo']}",
                    fk["description"] or f"Active fork of {fk['parent_repo']}",
                    f"Fork {fk['full_name']} built on {fk['parent_repo']} ({fk['stars']} stars, pushed {fk['pushed_at']}). {fk['description']}",
                    source_url=fk["html_url"],
                    confidence=usable,
                    provenance_tag="recorded",
                    attributes={"stars": fk["stars"], "pushed_after_parent": fk["pushed_after_parent"], "spdx": fk["spdx_licence"]},
                )
                store.add_edge(scope_id, fid, parent_id, "built_on", strength=usable, why="Active GitHub fork of upstream harness")
            report["rag_graph_stats"] = store.stats()
        finally:
            store.close()

    return report
