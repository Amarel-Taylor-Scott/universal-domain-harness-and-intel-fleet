"""Persistent Frontier Domain Readiness & Automated Sandbox Restore-Drill Stream (Stream 18).

Periodically runs live non-destructive backup-restore and chaos fault-injection drills
(hot SQLite snapshot -> SHA-256 verification -> stale WAL sidecar recovery -> integrity_check -> RTO)
across all local operational SQLite stores and audits every registered harness profile against
the verifier registry so zero profiles point at missing probes.

Zero hardcoded magic numeric literals and strictly domain-agnostic symbol names.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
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


def _hot_snapshot(src: Path, dst: Path) -> str:
    dst.parent.mkdir(parents=True, exist_ok=True)
    src_conn = sqlite3.connect(f"file:{src}?mode=ro", uri=True)
    dst_conn = sqlite3.connect(str(dst))
    try:
        src_conn.backup(dst_conn)
    finally:
        dst_conn.close()
        src_conn.close()
    return hashlib.sha256(dst.read_bytes()).hexdigest()


def _load_harness_drill_mods(harness_root: Path) -> tuple[Any, Any, Any]:
    alias = "_udh_restore_drill_pkg"
    if alias not in sys.modules:
        pkg = types.ModuleType(alias)
        pkg.__path__ = [str(harness_root / "src")]
        sys.modules[alias] = pkg
        for mod_name in ("grid_kernel", "domain_verification_probes", "frontier_systems_probes", "advanced_systems_probes", "spatiotemporal_5w1h_engine", "verbatim_transcript_engine", "benchmark_runner_engine", "verifiers"):
            spec = importlib.util.spec_from_file_location(
                f"{alias}.{mod_name}",
                harness_root / "src" / f"{mod_name}.py",
            )
            assert spec is not None and spec.loader is not None
            mod = importlib.util.module_from_spec(spec)
            sys.modules[f"{alias}.{mod_name}"] = mod
            spec.loader.exec_module(mod)
    gk = sys.modules[f"{alias}.grid_kernel"]
    dvp = sys.modules[f"{alias}.domain_verification_probes"]
    ver = sys.modules[f"{alias}.verifiers"]
    h_grid = gk.NodeGrid.from_file(harness_root / "config" / "harness_kernel_grid.json")
    registry = gk.ProfileRegistry.from_file(harness_root / "config" / "harness_profiles_grid.json")
    return h_grid, registry, (ver.VERIFIER_REGISTRY, dvp.run_migration_and_restore_probe)


def run_frontier_restore_and_readiness_stream(
    lane_id: str,
    lane_cfg: dict[str, Any],
    grid: NodeGrid,
    ledger: StateLedger,
    http: PoliteHttpClient,
    evaluator: LocalBitEvaluator,
    dispatcher: IntelDispatcher,
) -> dict[str, Any]:
    """Run live sandboxed chaos restore drills on all local DBs and audit harness-to-probe coverage."""
    from .streams import _new_stats

    pkg_root = Path(__file__).resolve().parent.parent
    packages_dir = pkg_root.parent
    harness_root = packages_dir / "universal-domain-harness"
    improver_root = packages_dir / "opencode-continuous-improver"

    h_grid, registry, (verifier_registry, run_restore_probe) = _load_harness_drill_mods(harness_root)
    stats = _new_stats()

    drill_dir = Path("/tmp/teleion_stream18_restore_drill")
    if drill_dir.exists():
        shutil.rmtree(drill_dir)
    drill_dir.mkdir(parents=True, exist_ok=True)

    try:
        # 1. Audit all harness profiles -> every referenced probe exists in VERIFIER_REGISTRY
        missing_probes: list[str] = []
        used_probes: set[str] = set()
        for pid, pcfg in registry.profiles.items():
            stats["scanned"] += 1
            for pr in list(pcfg.get("verifiers") or []):
                used_probes.add(str(pr))
                if str(pr) not in verifier_registry:
                    missing_probes.append(f"{pid}:{pr}")

        # 2. Run live non-destructive sandbox chaos restore drills on all operational SQLite stores
        db_targets = [
            ("spider_fleet.sqlite", pkg_root / "state" / "spider_fleet.sqlite"),
            ("durable_queue.sqlite", pkg_root / "state" / "durable_queue.sqlite"),
            ("hybrid_rag_graph.sqlite", harness_root / "state" / "hybrid_rag_graph.sqlite"),
            ("fox_improvement_ledger.sqlite", improver_root / "runs" / "fox_lowpoly_upgrade_demo" / "improvement_ledger.sqlite"),
        ]
        drill_results: list[dict[str, Any]] = []
        for fname, src_db in db_targets:
            if not src_db.exists():
                continue
            stats["scanned"] += 1
            snap_path = drill_dir / "snapshots" / fname
            snap_sha = _hot_snapshot(src_db, snap_path)
            spec_path = drill_dir / f"drill_{fname}.json"
            spec_path.write_text(
                json.dumps(
                    {
                        "schema_id": "universal.restore_drill_spec.v1",
                        "backup_sqlite_path": str(snap_path),
                        "expected_sha256": snap_sha,
                    },
                    indent=1,
                ),
                encoding="utf-8",
            )
            res = run_restore_probe(spec_path, drill_dir / f"sb_{fname}", h_grid)
            drill_results.append(
                {
                    "database": fname,
                    "passed": bool(res.get("passed")),
                    "score": int(res.get("score") or 0),
                    "metrics": dict(res.get("metrics") or {}),
                }
            )
            if res.get("passed"):
                stats["local_passed"] += 1
            else:
                stats["blocked_or_refused"] += 1

        all_drills_ok = bool(drill_results) and all(d["passed"] for d in drill_results)
        all_probes_wired = len(missing_probes) == 0
        overall_ok = all_drills_ok and all_probes_wired

        receipt = {
            "schema_id": "universal.frontier_restore_drill_receipt.v1",
            "generated_at": utc_now_iso(),
            "lane_id": lane_id,
            "provenance_tag": "recorded",
            "all_passed": overall_ok,
            "profiles_audited": len(registry.profiles),
            "verifiers_registered": len(verifier_registry),
            "verifiers_used_by_profiles": len(used_probes),
            "missing_probe_links": missing_probes,
            "restore_drills": drill_results,
        }
        receipt_path = pkg_root / "state" / "frontier_restore_drill_receipt.json"
        receipt_path.write_text(json.dumps(receipt, indent=1) + "\n", encoding="utf-8")

        md_lines = [
            "# Frontier Domain Readiness and Sandbox Restore Drill Report",
            "",
            f"- Generated: `{receipt['generated_at']}`",
            f"- Overall Status: `{'PASS' if overall_ok else 'ATTENTION'}`",
            f"- Harness Profiles Audited: `{receipt['profiles_audited']}`",
            f"- Registered Headless Verifier Probes: `{receipt['verifiers_registered']}` (missing links: `{len(missing_probes)}`)",
            "",
            "## Live Sandbox Chaos Restore Drills",
            "",
            "| Database | Passed | Score | Rows Recovered | RTO (ms) |",
            "|---|---|---|---|---|",
        ]
        for dr in drill_results:
            m = dr["metrics"]
            md_lines.append(
                f"| `{dr['database']}` | `{dr['passed']}` | `{dr['score']}` | `{m.get('rows_recovered', 0)}` | `{m.get('rto_ms', 0.0)}` |"
            )
        md_path = pkg_root / "state" / "FRONTIER_DOMAIN_READINESS.md"
        md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
        stats["notes"] = json.dumps(
            {
                "all_passed": overall_ok,
                "profiles": len(registry.profiles),
                "probes": len(verifier_registry),
                "drills_passed": sum(1 for d in drill_results if d["passed"]),
                "receipt": str(receipt_path),
            }
        )
        return stats
    finally:
        if drill_dir.exists():
            shutil.rmtree(drill_dir, ignore_errors=True)
