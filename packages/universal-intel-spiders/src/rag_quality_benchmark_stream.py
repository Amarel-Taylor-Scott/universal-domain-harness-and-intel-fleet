"""Persistent Live Hybrid RAG + Graph Search Ranking Benchmark Stream (Stream 20).

Periodically samples real nodes across active scopes inside universal-domain-harness's
live hybrid_rag_graph.sqlite store, generates grounded retrieval queries from their
titles/bodies, executes live hybrid FTS5 + cosine vector + graph retrieval, and grades
exact NDCG@k, MRR@k, and Recall@k using ir_stats_and_differential_probe.

Zero hardcoded magic numeric literals and strictly domain-agnostic symbol names.
"""
from __future__ import annotations

import importlib.util
import json
import sqlite3
import sys
import types
from pathlib import Path
from typing import Any

from .dispatcher import IntelDispatcher
from .evaluator import LocalBitEvaluator
from .grid_config import NodeGrid
from .http_client import PoliteHttpClient
from .state_ledger import StateLedger, utc_now_iso


def _load_harness_ir_mods(harness_root: Path) -> tuple[Any, Any, Any]:
    alias = "_udh_rag_ir_bench_pkg"
    if alias not in sys.modules:
        pkg = types.ModuleType(alias)
        pkg.__path__ = [str(harness_root / "src")]
        sys.modules[alias] = pkg
        for mod_name in ("grid_kernel", "hybrid_rag_graph", "advanced_systems_probes"):
            spec = importlib.util.spec_from_file_location(
                f"{alias}.{mod_name}",
                harness_root / "src" / f"{mod_name}.py",
            )
            assert spec is not None and spec.loader is not None
            mod = importlib.util.module_from_spec(spec)
            sys.modules[f"{alias}.{mod_name}"] = mod
            spec.loader.exec_module(mod)
    gk = sys.modules[f"{alias}.grid_kernel"]
    hrg = sys.modules[f"{alias}.hybrid_rag_graph"]
    asp = sys.modules[f"{alias}.advanced_systems_probes"]
    h_grid = gk.NodeGrid.from_file(harness_root / "config" / "harness_kernel_grid.json")
    return h_grid, hrg.HybridRagGraphStore, asp.run_ir_stats_and_differential_probe


def run_live_search_and_rag_benchmark_stream(
    lane_id: str,
    lane_cfg: dict[str, Any],
    grid: NodeGrid,
    ledger: StateLedger,
    http: PoliteHttpClient,
    evaluator: LocalBitEvaluator,
    dispatcher: IntelDispatcher,
) -> dict[str, Any]:
    """Run live NDCG@k / MRR@k / Recall@k ranking evaluation over the live local Hybrid RAG + Graph SQLite DB."""
    from .streams import _new_stats

    pkg_root = Path(__file__).resolve().parent.parent
    harness_root = pkg_root.parent / "universal-domain-harness"
    rag_db = harness_root / "state" / "hybrid_rag_graph.sqlite"
    h_grid, store_cls, run_ir_probe = _load_harness_ir_mods(harness_root)
    stats = _new_stats()

    top_k = h_grid.get_int("ir_eval_top_k")
    max_queries = h_grid.get_int("db_benchmark_query_trials")
    eval_queries: list[dict[str, Any]] = []

    if rag_db.exists():
        conn = sqlite3.connect(f"file:{rag_db}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        try:
            # Select non-superseded nodes with meaningful titles across scopes
            rows = conn.execute(
                """SELECT scope_id, node_id, title, short_text
                   FROM graph_nodes
                   WHERE length(trim(title)) > 0
                     AND coalesce(superseded_by, '') = ''
                   ORDER BY confidence DESC, node_id ASC
                   LIMIT ?""",
                (max_queries,),
            ).fetchall()
        finally:
            conn.close()

        store = store_cls(rag_db, h_grid)
        try:
            for r in rows:
                scope_id = str(r["scope_id"])
                nid = str(r["node_id"])
                title = str(r["title"]).strip()
                if not title:
                    continue
                stats["scanned"] += 1
                q_res = store.query_hybrid(scope_id, title, top_k=top_k)
                ranked_ids = [str(item["node_id"]) for item in list(q_res.get("results") or [])]
                eval_queries.append(
                    {
                        "scope_id": scope_id,
                        "query": title,
                        "ranked_ids": ranked_ids,
                        "relevance_map": {nid: 1.0},
                    }
                )
        finally:
            store.close()

    eval_payload = {
        "schema_id": "universal.ir_ranking_eval.v1",
        "top_k": top_k,
        "queries": eval_queries,
    }
    eval_path = pkg_root / "state" / "live_rag_ir_eval_input.json"
    eval_path.write_text(json.dumps(eval_payload, indent=1) + "\n", encoding="utf-8")
    probe_res = run_ir_probe(eval_path, pkg_root / "state", h_grid)

    if probe_res.get("passed"):
        stats["local_passed"] += len(eval_queries)
    else:
        stats["blocked_or_refused"] += 1

    receipt = {
        "schema_id": "universal.rag_ranking_benchmark_receipt.v1",
        "generated_at": utc_now_iso(),
        "lane_id": lane_id,
        "provenance_tag": "recorded",
        "passed": bool(probe_res.get("passed")),
        "score": int(probe_res.get("score") or 0),
        "metrics": dict(probe_res.get("metrics") or {}),
        "checks": dict(probe_res.get("checks") or {}),
    }
    receipt_path = pkg_root / "state" / "rag_ranking_benchmark_receipt.json"
    receipt_path.write_text(json.dumps(receipt, indent=1) + "\n", encoding="utf-8")

    m = receipt["metrics"]
    md_lines = [
        "# Live Hybrid RAG + Graph Retrieval Ranking Benchmark",
        "",
        f"- Generated: `{receipt['generated_at']}`",
        f"- Status: `{'PASS' if receipt['passed'] else 'ATTENTION'}` (Score: `{receipt['score']}/100`)",
        f"- Queries Benchmarked: `{m.get('queries_count', 0)}` at `top_k = {m.get('top_k', top_k)}`",
        f"- Mean NDCG@{m.get('top_k', top_k)}: `{m.get('mean_ndcg', 0.0)}`",
        f"- Mean MRR@{m.get('top_k', top_k)}: `{m.get('mean_mrr', 0.0)}`",
        f"- Mean Recall@{m.get('top_k', top_k)}: `{m.get('mean_recall', 0.0)}`",
    ]
    (pkg_root / "state" / "RAG_RANKING_BENCHMARK.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    stats["notes"] = json.dumps(
        {
            "passed": receipt["passed"],
            "mean_ndcg": m.get("mean_ndcg", 0.0),
            "mean_mrr": m.get("mean_mrr", 0.0),
            "mean_recall": m.get("mean_recall", 0.0),
            "receipt": str(receipt_path),
        }
    )
    return stats
