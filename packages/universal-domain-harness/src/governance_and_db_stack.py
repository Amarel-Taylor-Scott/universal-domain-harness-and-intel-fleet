"""Multi-Database Knowledge Stack Provisioner, Rule Enforcer, and Governance Hierarchy Verifier.

Provisions and benchmarks a 4-tier local + portable database architecture:
  1. SQLite WAL + FTS5 + Deterministic Cosine Vector + Typed Knowledge Graph
  2. Governance, Rules & Hierarchy SQLite WAL audit ledger
  3. DuckDB analytical warehouse + Parquet snapshot export (when duckdb is installed)
  4. Portable PostgreSQL + pgvector (HNSW) + tsvector (GIN) + Row-Level Security DDL

Also validates organizational/agent hierarchy DAGs (acyclicity, permission monotonicity,
Maker != Checker separation of duties, escalation floors) and runs mechanical rule audits
producing cryptographically hashed receipts.

Zero hardcoded magic numeric literals and strictly domain-agnostic symbol names.
"""
from __future__ import annotations

import ast
import datetime as dt
import hashlib
import json
import re
import sqlite3
import time
from pathlib import Path
from typing import Any

from .grid_kernel import NodeGrid
from .hybrid_rag_graph import HybridRagGraphStore


ALLOWED_AST_LITERALS = {0, 1, -1, 0.0, 1.0}
SECRET_OR_PII_RE = re.compile(
    r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}"
    r"|\b(?:sk|pk|rk)_(?:live|test)_[A-Za-z0-9]+"
    r"|\bghp_[A-Za-z0-9]+"
    r"|\bAKIA[0-9A-Z]{16}\b"
    r"|-----BEGIN [A-Z ]+PRIVATE KEY-----",
    re.I,
)

GOVERNANCE_SQL = """
CREATE TABLE IF NOT EXISTS hierarchy_roles (
    role_id TEXT PRIMARY KEY,
    tier_level INTEGER NOT NULL,
    parent_role TEXT DEFAULT '',
    role_kind TEXT NOT NULL,
    permissions_json TEXT NOT NULL,
    escalation_target TEXT DEFAULT '',
    min_confidence_floor INTEGER NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS rule_audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    target_path TEXT NOT NULL,
    passed INTEGER NOT NULL,
    score INTEGER NOT NULL,
    violations_count INTEGER NOT NULL,
    receipt_sha256 TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS db_health_snapshots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stack_dir TEXT NOT NULL,
    passed INTEGER NOT NULL,
    score INTEGER NOT NULL,
    p95_query_ms REAL NOT NULL,
    duckdb_enabled INTEGER NOT NULL,
    created_at TEXT NOT NULL
);
"""

POSTGRES_PGVECTOR_DDL = """-- Portable PostgreSQL + pgvector + FTS + Typed Graph + Row-Level Security (RLS) DDL
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS knowledge_nodes (
    node_id TEXT PRIMARY KEY,
    scope_id TEXT NOT NULL,
    node_kind TEXT NOT NULL,
    title TEXT NOT NULL,
    short_text TEXT NOT NULL,
    body_text TEXT NOT NULL,
    source_url TEXT DEFAULT '',
    confidence INTEGER NOT NULL,
    provenance_tag TEXT NOT NULL,
    embedding vector(192),
    fts_doc tsvector GENERATED ALWAYS AS (
        to_tsvector('english', coalesce(title, '') || ' ' || coalesce(short_text, '') || ' ' || coalesce(body_text, ''))
    ) STORED,
    superseded_by TEXT DEFAULT '',
    valid_from TIMESTAMPTZ NOT NULL DEFAULT now(),
    valid_to TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_kn_scope_kind ON knowledge_nodes (scope_id, node_kind);
CREATE INDEX IF NOT EXISTS idx_kn_fts_gin ON knowledge_nodes USING GIN (fts_doc);
CREATE INDEX IF NOT EXISTS idx_kn_vec_hnsw ON knowledge_nodes USING hnsw (embedding vector_cosine_ops);

CREATE TABLE IF NOT EXISTS knowledge_edges (
    edge_id BIGSERIAL PRIMARY KEY,
    scope_id TEXT NOT NULL,
    from_node TEXT NOT NULL REFERENCES knowledge_nodes(node_id) ON DELETE CASCADE,
    to_node TEXT NOT NULL REFERENCES knowledge_nodes(node_id) ON DELETE CASCADE,
    edge_kind TEXT NOT NULL,
    strength INTEGER NOT NULL,
    why TEXT DEFAULT '',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (scope_id, from_node, to_node, edge_kind)
);

CREATE INDEX IF NOT EXISTS idx_ke_from ON knowledge_edges (scope_id, from_node);
CREATE INDEX IF NOT EXISTS idx_ke_to ON knowledge_edges (scope_id, to_node);

ALTER TABLE knowledge_nodes ENABLE ROW LEVEL SECURITY;
ALTER TABLE knowledge_edges ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS scope_isolation_nodes ON knowledge_nodes;
CREATE POLICY scope_isolation_nodes ON knowledge_nodes
    USING (scope_id = current_setting('app.current_scope_id', true));

DROP POLICY IF EXISTS scope_isolation_edges ON knowledge_edges;
CREATE POLICY scope_isolation_edges ON knowledge_edges
    USING (scope_id = current_setting('app.current_scope_id', true));
"""


def _utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _score_checks(checks: dict[str, bool], grid: NodeGrid) -> int:
    if not checks:
        return 0
    passed = sum(1 for v in checks.values() if v)
    return int(round(float(grid.get_int("analog_scale_max")) * float(passed) / float(len(checks))))


def validate_governance_hierarchy(
    hierarchy_doc: dict[str, Any],
    grid: NodeGrid,
    out_path: Path | None = None,
) -> dict[str, Any]:
    """Validate an agent/org hierarchy DAG for acyclicity, permission ceilings, and Maker != Checker."""
    tiers = list(hierarchy_doc.get("tiers") or [])
    by_id: dict[str, dict[str, Any]] = {str(t["role_id"]): t for t in tiers if t.get("role_id")}
    roots = [r for r in tiers if not str(r.get("parent_role") or "").strip()]
    min_tiers = grid.get_int("governance_min_hierarchy_tiers")

    # 1. Cycle detection via DFS coloring (0=unvisited, 1=visiting, -1=visited)
    state: dict[str, int] = {rid: 0 for rid in by_id}
    has_cycle = False
    orphan_parents: list[str] = []
    for rid, role in by_id.items():
        par = str(role.get("parent_role") or "").strip()
        if par and par not in by_id:
            orphan_parents.append(f"{rid}->{par}")

    def _visit(node_id: str) -> None:
        nonlocal has_cycle
        state[node_id] = 1
        par = str(by_id[node_id].get("parent_role") or "").strip()
        if par and par in by_id:
            if state[par] == 1:
                has_cycle = True
            elif state[par] == 0:
                _visit(par)
        state[node_id] = -1

    for rid in by_id:
        if state[rid] == 0:
            _visit(rid)

    # 2. Permission monotonicity: child permissions must be subset of ancestor/constitution ceiling
    #    (except constitution root itself; tier_3 builder 'author_changes' must be permitted by root constitution)
    root_perms: set[str] = set()
    for rt in roots:
        root_perms.update(str(p) for p in list(rt.get("allowed_permissions") or []))

    escalation_violations: list[str] = []
    tier_order_violations: list[str] = []
    maker_checker_violations: list[str] = []
    missing_escalation: list[str] = []
    has_reviewer_role = False

    for rid, role in by_id.items():
        perms = set(str(p) for p in list(role.get("allowed_permissions") or []))
        par_id = str(role.get("parent_role") or "").strip()
        lvl = int(role.get("tier_level") or 0)
        kind = str(role.get("role_kind") or "").lower()

        if kind == "reviewer" or "review_and_approve" in perms:
            has_reviewer_role = True

        # No permission outside root constitution
        if root_perms and not perms.issubset(root_perms):
            extra = sorted(perms - root_perms)
            escalation_violations.append(f"{rid} exceeds constitution ceiling: {extra}")

        # Tier level must strictly increase below parent
        if par_id and par_id in by_id:
            par_lvl = int(by_id[par_id].get("tier_level") or 0)
            if lvl <= par_lvl:
                tier_order_violations.append(f"{rid}(tier {lvl}) <= parent {par_id}(tier {par_lvl})")
            if not str(role.get("escalation_target") or "").strip():
                missing_escalation.append(rid)

        # Strict Maker != Checker separation for non-constitution roles
        if kind != "constitution" and "author_changes" in perms and (
            "review_and_approve" in perms or "promote_verified_release" in perms
        ):
            maker_checker_violations.append(f"{rid} combines author_changes with review/promote")

    checks = {
        "schema_valid": str(hierarchy_doc.get("schema_id") or "") == "universal.governance_hierarchy.v1",
        "min_tiers_present": len(tiers) >= min_tiers,
        "single_or_valid_root_constitution": len(roots) >= 1,
        "acyclic_dag_verified": not has_cycle and len(orphan_parents) == 0,
        "strict_tier_monotonicity": len(tier_order_violations) == 0,
        "permission_ceiling_enforced": len(escalation_violations) == 0,
        "maker_checker_separation_enforced": len(maker_checker_violations) == 0 and has_reviewer_role,
        "escalation_paths_declared": len(missing_escalation) == 0,
    }
    report = {
        "schema_id": "universal.governance_hierarchy_audit.v1",
        "generated_at": _utc_now(),
        "hierarchy_name": str(hierarchy_doc.get("name") or ""),
        "passed": all(checks.values()),
        "score": _score_checks(checks, grid),
        "checks": checks,
        "metrics": {
            "total_roles": len(tiers),
            "root_count": len(roots),
            "has_cycle": has_cycle,
            "orphan_parents": orphan_parents,
            "tier_order_violations": tier_order_violations,
            "permission_escalation_violations": escalation_violations,
            "maker_checker_violations": maker_checker_violations,
            "missing_escalation_targets": missing_escalation,
        },
        "provenance_tag": "recorded",
    }
    if out_path is not None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
        report["written_path"] = str(out_path)
    return report


def run_rule_enforcement_audit(
    target_paths: list[Path],
    gov_cfg: dict[str, Any],
    grid: NodeGrid,
    out_path: Path | None = None,
) -> dict[str, Any]:
    """Mechanically audit one or more packages/folders against all active constitutional rules."""
    forbidden_terms = [str(w).lower() for w in list(gov_cfg.get("forbidden_domain_terms") or [])]
    max_files = grid.get_int("max_sample_files_code_probe")

    ast_violations: list[str] = []
    naming_violations: list[str] = []
    pii_violations: list[str] = []
    em_dash_violations: list[str] = []
    grid_errors: list[str] = []
    files_scanned = 0
    valid_grids = 0

    for root in target_paths:
        if not root.exists():
            continue
        candidates = [root] if root.is_file() else sorted(root.rglob("*"))
        for path in candidates:
            if files_scanned >= max_files:
                break
            if path.is_dir() or "__pycache__" in path.parts or ".git" in path.parts or "runs" in path.parts or "exports" in path.parts or "directories" in path.parts:
                continue
            if path.suffix not in (".py", ".json", ".md"):
                continue
            files_scanned += 1
            low_name = path.name.lower()
            is_governed_folder = any(part in ("src", "config", "tests") for part in path.parts)
            if is_governed_folder:
                for bad in forbidden_terms:
                    if bad in low_name:
                        naming_violations.append(f"filename:{path.name}:{bad}")

            try:
                text = path.read_text(encoding="utf-8", errors="replace")
            except Exception:
                continue

            if path.suffix in (".md", ".json") and "\u2014" in text:
                em_dash_violations.append(str(path))

            if path.suffix in (".py", ".json", ".md") and "tests" not in path.parts:
                hits = [m for m in SECRET_OR_PII_RE.findall(text) if "example." not in m.lower() and "local.invalid" not in m.lower()]
                if hits:
                    pii_violations.append(f"{path.name}:{len(hits)}")

            if path.suffix == ".py" and "src" in path.parts:
                try:
                    tree = ast.parse(text, filename=str(path))
                    for node in ast.walk(tree):
                        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
                            if node.value not in ALLOWED_AST_LITERALS:
                                ast_violations.append(f"{path.name}:{node.lineno}={node.value!r}")
                        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                            low_sym = node.name.lower()
                            for bad in forbidden_terms:
                                if bad in low_sym:
                                    naming_violations.append(f"symbol:{path.name}:{node.name}:{bad}")
                except SyntaxError as exc:
                    ast_violations.append(f"{path.name}:syntax_error:{exc.lineno}")

            if path.suffix == ".json" and "config" in path.parts:
                try:
                    doc = json.loads(text)
                    sid = str(doc.get("schema_id") or "").lower()
                    if sid:
                        valid_grids += 1
                        for bad in forbidden_terms:
                            if bad in sid:
                                naming_violations.append(f"schema_id:{path.name}:{sid}:{bad}")
                except Exception as exc:
                    grid_errors.append(f"{path.name}:{exc}")

    checks = {
        "files_scanned_nonzero": files_scanned > 0,
        "zero_hardcoded_magic_literals": len(ast_violations) == 0,
        "domain_agnostic_naming_enforced": len(naming_violations) == 0,
        "zero_pii_or_secret_leaks": len(pii_violations) == 0,
        "zero_em_dash_violations": len(em_dash_violations) == 0,
        "all_declarative_grids_valid": len(grid_errors) == 0,
    }
    payload = {
        "schema_id": "universal.rule_enforcement_receipt.v1",
        "generated_at": _utc_now(),
        "targets": [str(p) for p in target_paths],
        "passed": all(checks.values()),
        "score": _score_checks(checks, grid),
        "checks": checks,
        "metrics": {
            "files_scanned": files_scanned,
            "valid_grids": valid_grids,
            "ast_violations_count": len(ast_violations),
            "naming_violations_count": len(naming_violations),
            "pii_violations_count": len(pii_violations),
            "em_dash_violations_count": len(em_dash_violations),
            "grid_errors_count": len(grid_errors),
        },
        "violation_samples": {
            "ast": ast_violations[: grid.get_int("relation_hits_per_lens")],
            "naming": naming_violations[: grid.get_int("relation_hits_per_lens")],
            "pii": pii_violations[: grid.get_int("relation_hits_per_lens")],
            "em_dash": em_dash_violations[: grid.get_int("relation_hits_per_lens")],
            "grid_errors": grid_errors[: grid.get_int("relation_hits_per_lens")],
        },
        "provenance_tag": "recorded",
    }
    payload["sha256"] = hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()
    if out_path is not None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(payload, indent=1) + "\n", encoding="utf-8")
        payload["written_path"] = str(out_path)
    return payload


def provision_and_benchmark_db_stack(
    stack_dir: Path,
    gov_cfg: dict[str, Any],
    grid: NodeGrid,
    scope_prefix: str = "tenant_alpha",
) -> dict[str, Any]:
    """Provision SQLite WAL (RAG+Graph), Governance SQLite, DuckDB+Parquet, and Postgres/pgvector DDL, then benchmark."""
    stack_dir.mkdir(parents=True, exist_ok=True)
    rag_db = stack_dir / "knowledge_graph_rag.sqlite"
    gov_db = stack_dir / "governance_rules_hierarchy.sqlite"
    pg_ddl = stack_dir / "postgres_pgvector_rls.sql"
    duck_db = stack_dir / "analytics_metrics.duckdb"
    parquet_out = stack_dir / "events_snapshot.parquet"

    # 1. Write portable Postgres + pgvector + RLS DDL
    pg_ddl.write_text(POSTGRES_PGVECTOR_DDL, encoding="utf-8")

    # 2. Provision & live-test SQLite WAL Hybrid RAG + Typed Graph
    store = HybridRagGraphStore(rag_db, grid)
    try:
        scope_a = f"{scope_prefix}_a"
        scope_b = f"{scope_prefix}_b"
        store.upsert_node(scope_a, "doc_v1", "rule", "Old latency budget 2025", "Budget 400 ms", "Legacy retrieval latency SLA ceiling was 400 ms.", "https://example.org/sla-v1", grid.get_int("usable_confidence_floor"), "recorded")
        store.upsert_node(scope_a, "doc_v2", "rule", "Updated latency budget 2026", "Budget 120 ms", "Current retrieval latency SLA ceiling is 120 ms with WAL and FTS5.", "https://example.org/sla-v2", grid.get_int("high_value_confidence_floor"), "recorded")
        store.upsert_node(scope_a, "doc_alt", "measurement", "Secondary benchmark note", "Observed 180 ms under cold cache", "Cold-cache latency observation conflicts with warm SLA target.", "https://example.org/bench", grid.get_int("usable_confidence_floor"), "benchmark")
        store.upsert_node(scope_b, "doc_secret_b", "fact", "Isolated scope B record", "Confidential scope B", "Must never leak into scope A hybrid retrieval queries.", "", grid.get_int("high_value_confidence_floor"), "recorded")
        store.add_edge(scope_a, "doc_v2", "doc_v1", "newer_than", grid.get_int("high_value_confidence_floor"), "2026 SLA supersedes 2025 SLA")
        store.add_edge(scope_a, "doc_v2", "doc_alt", "disagrees_with", grid.get_int("usable_confidence_floor"), "Warm SLA differs from cold-cache reading")

        # Measure real query latencies
        latencies_ms: list[float] = []
        trials = grid.get_int("db_benchmark_query_trials")
        last_res: dict[str, Any] = {}
        for _ in range(trials):
            t0 = time.perf_counter()
            last_res = store.query_hybrid(scope_a, "retrieval latency SLA ceiling WAL FTS5")
            latencies_ms.append((time.perf_counter() - t0) * float(grid.get_int("ms_per_second")))

        ids = [r["node_id"] for r in list(last_res.get("results") or [])]
        top_is_v2 = bool(ids) and ids[0] == "doc_v2"
        supersession_ok = ("doc_v2" in ids) and ("doc_v1" not in ids)
        isolation_ok = "doc_secret_b" not in ids
        conflict_ok = len(list(last_res.get("conflicts_detected") or [])) >= 1
        journal_mode = str(store.conn.execute("PRAGMA journal_mode").fetchone()[0]).lower()
        integrity = str(store.conn.execute("PRAGMA integrity_check").fetchone()[0]).lower()
        rag_stats = store.stats()
    finally:
        store.close()

    latencies_ms.sort()
    p95_idx = min(len(latencies_ms) - 1, int(float(len(latencies_ms)) * grid.get_float("pixel_percentile_high")))
    p95_ms = float(latencies_ms[p95_idx]) if latencies_ms else 0.0

    # 3. Provision Governance & Hierarchy SQLite WAL database
    busy_ms = grid.get_int("rag_sqlite_busy_timeout_ms")
    g_conn = sqlite3.connect(str(gov_db))
    try:
        g_conn.execute("PRAGMA journal_mode=WAL")
        g_conn.execute("PRAGMA foreign_keys=ON")
        g_conn.execute(f"PRAGMA busy_timeout={busy_ms}")
        g_conn.executescript(GOVERNANCE_SQL)
        hierarchy_doc = dict(gov_cfg.get("default_hierarchy") or {})
        now = _utc_now()
        for role in list(hierarchy_doc.get("tiers") or []):
            g_conn.execute(
                """INSERT OR REPLACE INTO hierarchy_roles
                   (role_id, tier_level, parent_role, role_kind, permissions_json, escalation_target, min_confidence_floor, updated_at)
                   VALUES(?,?,?,?,?,?,?,?)""",
                (
                    str(role["role_id"]),
                    int(role["tier_level"]),
                    str(role.get("parent_role") or ""),
                    str(role.get("role_kind") or ""),
                    json.dumps(list(role.get("allowed_permissions") or [])),
                    str(role.get("escalation_target") or ""),
                    int(role.get("min_confidence_floor") or grid.get_int("usable_confidence_floor")),
                    now,
                ),
            )
        g_conn.commit()
        gov_roles_count = int(g_conn.execute("SELECT COUNT(*) FROM hierarchy_roles").fetchone()[0])
    finally:
        g_conn.close()

    # 4. Provision & benchmark real DuckDB analytical warehouse + Parquet snapshot (if installed)
    duckdb_ok = False
    duckdb_rows = 0
    parquet_ok = False
    try:
        import duckdb

        d_conn = duckdb.connect(str(duck_db))
        d_conn.execute(
            "CREATE TABLE IF NOT EXISTS telemetry_events "
            "(event_id INTEGER, scope_id VARCHAR, metric_name VARCHAR, metric_val DOUBLE, recorded_at VARCHAR)"
        )
        d_conn.execute("DELETE FROM telemetry_events")
        for idx, lat in enumerate(latencies_ms):
            d_conn.execute(
                "INSERT INTO telemetry_events VALUES (?, ?, ?, ?, ?)",
                [idx + 1, scope_a, "hybrid_query_ms", float(lat), _utc_now()],
            )
        duckdb_rows = int(d_conn.execute("SELECT COUNT(*) FROM telemetry_events").fetchone()[0])
        d_conn.execute(f"COPY telemetry_events TO '{parquet_out}' (FORMAT PARQUET)")
        d_conn.close()
        duckdb_ok = duckdb_rows == len(latencies_ms)
        parquet_ok = parquet_out.exists() and parquet_out.stat().st_size > 0
    except Exception:
        duckdb_ok = False

    checks = {
        "sqlite_wal_mode_active": journal_mode == "wal",
        "sqlite_integrity_ok": integrity == "ok",
        "hybrid_fts_vector_graph_recall_ok": top_is_v2,
        "temporal_supersession_verified": supersession_ok,
        "tenant_scope_isolation_verified": isolation_ok,
        "conflict_edge_surfacing_verified": conflict_ok,
        "query_p95_within_sla": p95_ms <= float(grid.get_int("db_p95_latency_budget_ms")),
        "governance_roles_db_populated": gov_roles_count >= grid.get_int("governance_min_hierarchy_tiers"),
        "postgres_pgvector_rls_ddl_written": pg_ddl.exists() and "ENABLE ROW LEVEL SECURITY" in pg_ddl.read_text(encoding="utf-8"),
        "duckdb_and_parquet_verified": duckdb_ok and parquet_ok,
    }
    receipt = {
        "schema_id": "universal.db_stack_health_receipt.v1",
        "generated_at": _utc_now(),
        "stack_dir": str(stack_dir),
        "passed": all(checks.values()),
        "score": _score_checks(checks, grid),
        "checks": checks,
        "metrics": {
            "sqlite_journal_mode": journal_mode,
            "sqlite_integrity": integrity,
            "p95_query_ms": p95_ms,
            "query_trials": len(latencies_ms),
            "rag_graph_stats": rag_stats,
            "governance_roles_count": gov_roles_count,
            "duckdb_rows": duckdb_rows,
            "parquet_bytes": parquet_out.stat().st_size if parquet_out.exists() else 0,
        },
        "artifacts": {
            "rag_graph_sqlite": str(rag_db),
            "governance_sqlite": str(gov_db),
            "duckdb_warehouse": str(duck_db),
            "parquet_snapshot": str(parquet_out),
            "postgres_pgvector_ddl": str(pg_ddl),
        },
        "provenance_tag": "benchmark",
    }
    receipt_path = stack_dir / "db_stack_health_receipt.json"
    receipt_path.write_text(json.dumps(receipt, indent=1) + "\n", encoding="utf-8")
    receipt["written_path"] = str(receipt_path)
    return receipt
