"""Intel-first and optional private Org Brain preflight retrieval client.

Normalizes hyphenated queries for FTS5 safety, paces requests cleanly, deduplicates
hits across queries, buckets exemplars/releases/assets/rules, and outputs an analog
0 to 100 preflight grounding score.
"""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from typing import Any

from .grid_kernel import NodeGrid


class PreflightRetriever:
    """Retrieves structured grounding bundles from public Intel and optional private Org Brains."""

    def __init__(self, grid: NodeGrid) -> None:
        self.grid = grid
        self.base_url = str(grid.get("intel_base_url")).rstrip("/")
        self._last_call = 0.0

    def _pace(self) -> None:
        spacing = float(self.grid.get_int("intel_api_spacing_ms")) / float(self.grid.get_int("ms_per_second"))
        elapsed = time.monotonic() - self._last_call
        if self._last_call > 0.0 and elapsed < spacing:
            time.sleep(spacing - elapsed)
        self._last_call = time.monotonic()

    def _get_json(self, url: str, bearer_token: str = "") -> tuple[bool, dict[str, Any]]:
        self._pace()
        headers = {
            "User-Agent": str(self.grid.get("user_agent")),
            "Accept": "application/json",
        }
        if bearer_token:
            headers["Authorization"] = f"Bearer {bearer_token}"
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=self.grid.get_int("http_timeout_seconds")) as resp:
                return True, json.loads(resp.read().decode("utf-8", "replace"))
        except Exception as exc:
            return False, {"error": type(exc).__name__}

    def query_items(self, query_text: str) -> list[dict[str, Any]]:
        normalized = query_text.replace("-", " ").strip()
        if not normalized:
            return []
        url = f"{self.base_url}/items.json?{urllib.parse.urlencode({'q': normalized})}"
        ok, data = self._get_json(url)
        if not ok:
            return []
        limit = self.grid.get_int("max_items_per_preflight_query")
        return list(data.get("items") or [])[:limit]

    def ask_question(self, question: str) -> dict[str, Any]:
        normalized = question.replace("-", " ").strip()
        if not normalized:
            return {}
        url = f"{self.base_url}/ask.json?{urllib.parse.urlencode({'q': normalized})}"
        ok, data = self._get_json(url)
        return data if ok else {}

    def retrieve_bundle(
        self,
        profile_cfg: dict[str, Any],
        task_prompt: str,
        private_org_brain_url: str = "",
        private_org_brain_key: str = "",
    ) -> dict[str, Any]:
        """Execute Stage 1 preflight retrieval and bucket results cleanly."""
        max_q = self.grid.get_int("max_preflight_queries_per_run")
        queries = list(profile_cfg.get("preflight_queries") or [])
        if task_prompt.strip():
            queries = [task_prompt.strip()] + queries
        queries = queries[:max_q]

        seen_keys: set[str] = set()
        buckets: dict[str, list[dict[str, Any]]] = {
            "exemplars_and_code": [],
            "releases_and_rules": [],
            "assets_and_datasets": [],
            "market_and_benchmarks": [],
            "skills_and_guides": [],
            "private_org_brain": [],
        }

        query_receipts: list[dict[str, Any]] = []
        for q in queries:
            hits = self.query_items(q)
            query_receipts.append({"query": q, "hits": len(hits)})
            for item in hits:
                dedupe_key = str(item.get("link") or item.get("id") or item.get("title") or "").strip().lower()
                if not dedupe_key or dedupe_key in seen_keys:
                    continue
                seen_keys.add(dedupe_key)
                compact = {
                    "id": item.get("id", ""),
                    "title": item.get("title", ""),
                    "short": item.get("short", ""),
                    "kind": item.get("kind", ""),
                    "topic": item.get("topic", ""),
                    "level": item.get("level", 0),
                    "link": item.get("link", ""),
                    "attributes": item.get("attributes") or item.get("attrs") or {},
                }
                kind = str(compact["kind"]).lower()
                if kind in ("code", "repository", "module"):
                    buckets["exemplars_and_code"].append(compact)
                elif kind in ("release", "rule", "breaking_change"):
                    buckets["releases_and_rules"].append(compact)
                elif kind in ("asset", "texture", "dataset", "rig"):
                    buckets["assets_and_datasets"].append(compact)
                elif kind in ("market", "measurement", "program"):
                    buckets["market_and_benchmarks"].append(compact)
                else:
                    buckets["skills_and_guides"].append(compact)

        ask_tmpl = str(profile_cfg.get("ask_template") or "{task}")
        ask_q = ask_tmpl.format(task=task_prompt.strip() or profile_cfg.get("display_name", ""))
        ask_resp = self.ask_question(ask_q)
        ask_hits = list(ask_resp.get("bits") or ask_resp.get("items") or ask_resp.get("results") or [])
        for item in ask_hits[: self.grid.get_int("max_items_per_preflight_query")]:
            dedupe_key = str(item.get("link") or item.get("id") or item.get("title") or "").strip().lower()
            if dedupe_key and dedupe_key not in seen_keys:
                seen_keys.add(dedupe_key)
                buckets["skills_and_guides"].append({
                    "id": item.get("id", ""),
                    "title": item.get("title", ""),
                    "short": item.get("short", ""),
                    "kind": item.get("kind", ""),
                    "level": item.get("level", 0),
                    "link": item.get("link", ""),
                })

        if private_org_brain_url and private_org_brain_key:
            p_url = f"{private_org_brain_url.rstrip('/')}/items.json?{urllib.parse.urlencode({'q': task_prompt.replace('-', ' ').strip()})}"
            p_ok, p_data = self._get_json(p_url, bearer_token=private_org_brain_key)
            if p_ok:
                for item in list(p_data.get("items") or [])[: self.grid.get_int("max_items_per_preflight_query")]:
                    buckets["private_org_brain"].append({
                        "id": item.get("id", ""),
                        "title": item.get("title", ""),
                        "short": item.get("short", ""),
                        "level": item.get("level", 0),
                    })

        total_unique = sum(len(v) for v in buckets.values())
        non_empty_buckets = sum(1 for k, v in buckets.items() if k != "private_org_brain" and len(v) > 0)
        target_hits = max(1, self.grid.get_int("max_items_per_preflight_query"))
        coverage_ratio = min(1.0, float(total_unique) / float(target_hits))
        scale_max = float(self.grid.get_int("analog_scale_max"))
        usable_floor = float(self.grid.get_int("usable_confidence_floor"))
        bonus_room = max(0.0, scale_max - usable_floor)
        diversity_ratio = min(1.0, float(non_empty_buckets) / float(max(1, len(buckets) - 1)))
        preflight_score = int(round(coverage_ratio * usable_floor + diversity_ratio * bonus_room)) if total_unique > 0 else 0

        return {
            "task": task_prompt,
            "query_receipts": query_receipts,
            "ask_query": ask_q,
            "ask_hits": len(ask_hits),
            "total_unique_hits": total_unique,
            "preflight_score": min(self.grid.get_int("analog_scale_max"), max(0, preflight_score)),
            "buckets": buckets,
        }
