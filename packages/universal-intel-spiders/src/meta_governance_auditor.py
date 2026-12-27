"""Persistent Meta-Governance, Multi-Database Integrity & Rule Conformance Auditor Stream.

Periodically audits live fleet telemetry, durable queue health, local Hybrid RAG + Graph
SQLite WAL integrity, constitutional rule enforcement across all governed packages, and
multi-tier hierarchy validity, emitting timestamped Markdown and JSON receipts.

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
from .durable_queue import DurableJobQueue
from .evaluator import LocalBitEvaluator
from .grid_config import NodeGrid
from .http_client import PoliteHttpClient
from .state_ledger import StateLedger, utc_now_iso


def _load_harness_governance(harness_root: Path) -> tuple[Any, Any]:
    alias = "_udh_meta_gov_pkg"
    if alias not in sys.modules:
        pkg = types.ModuleType(alias)
        pkg.__path__ = [str(harness_root / "src")]
        sys.modules[alias] = pkg
        for mod_name in ("grid_kernel", "hybrid_rag_graph", "governance_and_db_stack"):
            spec = importlib.util.spec_from_file_location(
                f"{alias}.{mod_name}",
                harness_root / "src" / f"{mod_name}.py",
            )
            assert spec is not None and spec.loader is not None
            mod = importlib.util.module_from_spec(spec)
            sys.modules[f"{alias}.{mod_name}"] = mod
            spec.loader.exec_module(mod)
    gk = sys.modules[f"{alias}.grid_kernel"]
    gov = sys.modules[f"{alias}.governance_and_db_stack"]
    h_grid = gk.NodeGrid.from_file(harness_root / "config" / "harness_kernel_grid.json")
    return gov, h_grid


def run_meta_governance_auditor_stream(
    lane_id: str,
    lane_cfg: dict[str, Any],
    grid: NodeGrid,
    ledger: StateLedger,
    http: PoliteHttpClient,
    evaluator: LocalBitEvaluator,
    dispatcher: IntelDispatcher,
) -> dict[str, Any]:
    """Run continuous self-audit across fleet DBs, RAG+Graph WAL integrity, hierarchy DAG, and AST/naming rules."""
    from .streams import _new_stats

    pkg_root = Path(__file__).resolve().parent.parent
    packages_dir = pkg_root.parent
    harness_root = packages_dir / "universal-domain-harness"
    improver_root = packages_dir / "opencode-continuous-improver"

    stats = _new_stats()
    queue = DurableJobQueue(pkg_root / "state" / "durable_queue.sqlite", grid)
    try:
        fleet_summary = ledger.summary_stats()
        q_stats = queue.stats()
        stats["scanned"] += 1

        # 1. Verify RAG + Graph SQLite WAL integrity
        rag_db = harness_root / "state" / "hybrid_rag_graph.sqlite"
        rag_health: dict[str, Any] = {"exists": rag_db.exists(), "integrity": "missing", "nodes": 0, "edges": 0}
        if rag_db.exists():
            r_conn = sqlite3.connect(f"file:{rag_db}?mode=ro", uri=True)
            try:
                rag_health["integrity"] = str(r_conn.execute("PRAGMA integrity_check").fetchone()[0]).lower()
                rag_health["journal_mode"] = str(r_conn.execute("PRAGMA journal_mode").fetchone()[0]).lower()
                rag_health["nodes"] = int(r_conn.execute("SELECT COUNT(*) FROM graph_nodes").fetchone()[0])
                rag_health["edges"] = int(r_conn.execute("SELECT COUNT(*) FROM graph_edges").fetchone()[0])
            finally:
                r_conn.close()
            stats["scanned"] += 1

        # 2. Run hierarchy validation & mechanical rule enforcement across all 3 governed packages
        gov_mod, h_grid = _load_harness_governance(harness_root)
        gov_cfg = json.loads((harness_root / "config" / "governance_hierarchy_grid.json").read_text(encoding="utf-8"))
        hierarchy_res = gov_mod.validate_governance_hierarchy(dict(gov_cfg.get("default_hierarchy") or {}), h_grid)
        governed_targets = [p for p in (pkg_root, harness_root, improver_root) if p.exists()]
        rule_res = gov_mod.run_rule_enforcement_audit(governed_targets, gov_cfg, h_grid)
        stats["scanned"] += int(rule_res["metrics"]["files_scanned"])

        all_ok = (
            bool(hierarchy_res["passed"])
            and bool(rule_res["passed"])
            and rag_health.get("integrity") == "ok"
            and int(q_stats.get("dlq", 0)) == 0
        )
        receipt = {
            "schema_id": "universal.meta_governance_audit.v1",
            "generated_at": utc_now_iso(),
            "lane_id": lane_id,
            "all_healthy": all_ok,
            "fleet_summary": {
                "tracked_sources": fleet_summary.get("tracked_sources", 0),
                "total_submissions": fleet_summary.get("total_submissions", 0),
                "total_enrichments": fleet_summary.get("total_enrichments", 0),
                "submission_states": fleet_summary.get("submission_states", {}),
            },
            "durable_queue": q_stats,
            "rag_graph_db": rag_health,
            "hierarchy_audit": {
                "passed": hierarchy_res["passed"],
                "score": hierarchy_res["score"],
                "total_roles": hierarchy_res["metrics"]["total_roles"],
            },
            "rule_enforcement": {
                "passed": rule_res["passed"],
                "score": rule_res["score"],
                "metrics": rule_res["metrics"],
                "sha256": rule_res["sha256"],
            },
            "provenance_tag": "recorded",
        }
        receipt_path = pkg_root / "state" / "meta_governance_receipt.json"
        receipt_path.write_text(json.dumps(receipt, indent=1) + "\n", encoding="utf-8")

        md_path = pkg_root / "state" / "META_GOVERNANCE_AUDIT.md"
        md_lines = [
            "# Continuous Meta-Governance, Database & Rule Audit",
            "",
            f"- **Generated (UTC):** `{receipt['generated_at']}`",
            f"- **Overall Healthy:** `{all_ok}`",
            f"- **Fleet Telemetry:** `{fleet_summary.get('tracked_sources', 0)}` tracked sources, `{fleet_summary.get('total_submissions', 0)}` submissions, `{fleet_summary.get('total_enrichments', 0)}` enrichments, states `{fleet_summary.get('submission_states', {})}`",
            f"- **Durable Queue:** `{q_stats}`",
            f"- **Hybrid RAG + Graph SQLite:** integrity=`{rag_health.get('integrity')}`, journal=`{rag_health.get('journal_mode', '')}`, nodes=`{rag_health.get('nodes')}`, edges=`{rag_health.get('edges')}`",
            f"- **Governance Hierarchy DAG:** passed=`{hierarchy_res['passed']}`, score=`{hierarchy_res['score']}/100`, roles=`{hierarchy_res['metrics']['total_roles']}`",
            f"- **Constitutional Rule Enforcement (3 Packages):** passed=`{rule_res['passed']}`, score=`{rule_res['score']}/100`, files=`{rule_res['metrics']['files_scanned']}`, AST violations=`{rule_res['metrics']['ast_violations_count']}`, naming violations=`{rule_res['metrics']['naming_violations_count']}`, PII=`{rule_res['metrics']['pii_violations_count']}`, em dashes=`{rule_res['metrics']['em_dash_violations_count']}`",
            f"- **Receipt SHA-256:** `{rule_res['sha256']}`",
            "",
        ]
        md_path.write_text("\n".join(md_lines), encoding="utf-8")
        stats["notes"] = json.dumps({"all_healthy": all_ok, "receipt_path": str(receipt_path), "md_path": str(md_path)})
        return stats
    finally:
        queue.close()
