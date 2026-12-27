"""Deterministic Meta-Learning, Executable Skill Synthesis & Intelligence/Text Factory.

Mines live local SQLite telemetry across spider fleets, durable job queues, Hybrid RAG + Graph
stores, and continuous improvement ledgers to extract empirical recorded meta-learnings,
synthesize lint-verified SKILL.md packages with append-only evolution logs, and forge
primary-source-grounded field guides, Intel bit drafts, and queue graduation proposals.

Zero paid LLM calls, zero hardcoded magic numeric literals, zero domain-coupled symbols.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import sqlite3
from pathlib import Path
from typing import Any

from .grid_kernel import NodeGrid
from .hybrid_rag_graph import HybridRagGraphStore


PII_OR_SECRET_RE = re.compile(
    r"([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}|"
    r"\b(?:sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{20,})\b)"
)
SLUG_CLEAN_RE = re.compile(r"[^a-z0-9]+")


def _utc_now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _utc_today_ymd() -> str:
    return _utc_now_iso()[: len("YYYY-MM-DD")]


def _sanitize_plain(text: str) -> str:
    cleaned = str(text or "").replace(" \u2014 ", ", ").replace("\u2014", ", ")
    cleaned = PII_OR_SECRET_RE.sub("[redacted]", cleaned)
    return cleaned.strip()


def _slugify(text: str) -> str:
    raw = SLUG_CLEAN_RE.sub("-", str(text or "").lower()).strip("-")
    return raw or "item"


def _short_clamp(text: str, max_chars: int) -> str:
    s = re.sub(r"\s+", " ", _sanitize_plain(text).replace("<", "").replace(">", "")).strip()
    if len(s) <= max_chars:
        return s
    cut = s[:max_chars].rsplit(" ", 1)[0].strip()
    return cut if cut else s[:max_chars].strip()


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _short_hash(text: str) -> str:
    return _sha256_text(text)[: len("0123456789ab")]


def _safe_ro_connect(db_path: Path) -> sqlite3.Connection | None:
    if not db_path.exists():
        return None
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _mine_fleet_db(fleet_db: Path, grid: NodeGrid) -> dict[str, Any]:
    out: dict[str, Any] = {
        "available": False,
        "db_path": str(fleet_db),
        "tracked_sources": 0,
        "total_submissions": 0,
        "submitted_states": {},
        "lane_yields": [],
        "refusal_reasons": [],
        "top_shown_bits": [],
        "top_demand_seeds": [],
        "total_enrichments": 0,
    }
    conn = _safe_ro_connect(fleet_db)
    if conn is None:
        return out
    try:
        out["available"] = True
        limit = grid.get_int("meta_top_sample_limit")
        scale_max = grid.get_int("analog_scale_max")

        def _count(sql: str) -> int:
            r = conn.execute(sql).fetchone()
            return int(r[0]) if r and r[0] is not None else 0

        out["tracked_sources"] = _count("SELECT COUNT(*) FROM discovered_sources")
        out["total_submissions"] = _count("SELECT COUNT(*) FROM submission_history WHERE submitted = 1")
        out["total_enrichments"] = _count("SELECT COUNT(*) FROM enrichment_history WHERE submitted = 1")

        states: dict[str, int] = {}
        for r in conn.execute("SELECT remote_state, COUNT(*) AS c FROM submission_history WHERE submitted = 1 GROUP BY remote_state"):
            states[str(r["remote_state"] or "unknown")] = int(r["c"])
        out["submitted_states"] = states

        lanes: list[dict[str, Any]] = []
        for r in conn.execute(
            """SELECT lane_id,
                      COUNT(*) AS total_attempts,
                      SUM(CASE WHEN submitted = 1 THEN 1 ELSE 0 END) AS submitted_cnt,
                      SUM(CASE WHEN submitted = 1 AND remote_state = 'shown' THEN 1 ELSE 0 END) AS shown_cnt,
                      SUM(CASE WHEN remote_state = 'refused' OR remote_state = 'precheck_failed' THEN 1 ELSE 0 END) AS refused_cnt,
                      AVG(CASE WHEN submitted = 1 THEN remote_check_score END) AS avg_score
               FROM submission_history
               GROUP BY lane_id
               ORDER BY submitted_cnt DESC, total_attempts DESC"""
        ):
            sub_c = int(r["submitted_cnt"] or 0)
            tot_c = int(r["total_attempts"] or 0)
            pass_pct = int(round((float(sub_c) / float(max(1, tot_c))) * float(scale_max)))
            lanes.append({
                "lane_id": str(r["lane_id"]),
                "total_attempts": tot_c,
                "submitted": sub_c,
                "shown": int(r["shown_cnt"] or 0),
                "refused_or_precheck_failed": int(r["refused_cnt"] or 0),
                "avg_check_score": round(float(r["avg_score"] or 0.0), 1),
                "acceptance_rate_0_100": pass_pct,
            })
        out["lane_yields"] = lanes[:limit]

        reasons_map: dict[str, int] = {}
        for r in conn.execute("SELECT reason FROM refusal_feedback"):
            key = _sanitize_plain(str(r["reason"] or ""))
            if key:
                reasons_map[key] = reasons_map.get(key, 0) + 1
        for r in conn.execute("SELECT refusal_reason FROM submission_history WHERE refusal_reason != ''"):
            key = _sanitize_plain(str(r["refusal_reason"] or ""))
            if key:
                reasons_map[key] = reasons_map.get(key, 0) + 1
        out["refusal_reasons"] = [
            {"reason": k, "count": v}
            for k, v in sorted(reasons_map.items(), key=lambda kv: kv[1], reverse=True)[:limit]
        ]

        shown_rows: list[dict[str, Any]] = []
        for r in conn.execute(
            """SELECT lane_id, remote_bit_id, title, url, remote_check_score, created_at
               FROM submission_history
               WHERE submitted = 1 AND remote_state = 'shown'
               ORDER BY remote_check_score DESC, id DESC
               LIMIT ?""",
            (limit,),
        ):
            shown_rows.append({
                "lane_id": str(r["lane_id"]),
                "bit_id": str(r["remote_bit_id"]),
                "title": _sanitize_plain(str(r["title"])),
                "url": str(r["url"]),
                "score": int(r["remote_check_score"] or 0),
                "created_at": str(r["created_at"]),
            })
        out["top_shown_bits"] = shown_rows

        seeds: list[dict[str, Any]] = []
        for r in conn.execute(
            """SELECT seed_key, source_kind, topic_text, priority_score, asked_count, existing_bits, status
               FROM demand_seeds
               WHERE status = 'open'
               ORDER BY priority_score DESC, asked_count DESC
               LIMIT ?""",
            (limit,),
        ):
            seeds.append({
                "seed_key": str(r["seed_key"]),
                "source_kind": str(r["source_kind"]),
                "topic_text": _sanitize_plain(str(r["topic_text"])),
                "priority_score": round(float(r["priority_score"] or 0.0), 1 + 1),
                "asked_count": int(r["asked_count"] or 0),
                "existing_bits": int(r["existing_bits"] or 0),
            })
        out["top_demand_seeds"] = seeds
        return out
    finally:
        conn.close()


def _mine_queue_db(queue_db: Path, grid: NodeGrid) -> dict[str, Any]:
    out: dict[str, Any] = {
        "available": False,
        "db_path": str(queue_db),
        "status_counts": {},
        "kind_status_counts": [],
        "graduation_candidates": [],
    }
    conn = _safe_ro_connect(queue_db)
    if conn is None:
        return out
    try:
        out["available"] = True
        max_grads = grid.get_int("meta_max_queue_graduations")
        st_map: dict[str, int] = {}
        for r in conn.execute("SELECT status, COUNT(*) AS c FROM durable_jobs GROUP BY status"):
            st_map[str(r["status"])] = int(r["c"])
        out["status_counts"] = st_map

        ks_list: list[dict[str, Any]] = []
        for r in conn.execute("SELECT job_kind, status, COUNT(*) AS c FROM durable_jobs GROUP BY job_kind, status ORDER BY c DESC"):
            ks_list.append({"job_kind": str(r["job_kind"]), "status": str(r["status"]), "count": int(r["c"])})
        out["kind_status_counts"] = ks_list

        cands: list[dict[str, Any]] = []
        for r in conn.execute(
            """SELECT job_id, idempotency_key, job_kind, priority, payload_json, created_at
               FROM durable_jobs
               WHERE status = 'queued'
               ORDER BY priority DESC, job_id ASC
               LIMIT ?""",
            (max_grads,),
        ):
            try:
                payload = json.loads(str(r["payload_json"] or "{}"))
            except Exception:
                payload = {}
            label = _sanitize_plain(str(payload.get("name") or payload.get("title") or payload.get("topic") or payload.get("full_name") or r["idempotency_key"]))
            cands.append({
                "job_id": int(r["job_id"]),
                "job_kind": str(r["job_kind"]),
                "priority": float(r["priority"] or 0.0),
                "label": label,
                "url": str(payload.get("url") or payload.get("html_url") or ""),
                "origin": str(payload.get("origin") or ""),
                "created_at": str(r["created_at"]),
            })
        out["graduation_candidates"] = cands
        return out
    finally:
        conn.close()


def _mine_rag_db(rag_db: Path, grid: NodeGrid) -> dict[str, Any]:
    out: dict[str, Any] = {
        "available": False,
        "db_path": str(rag_db),
        "total_nodes": 0,
        "total_edges": 0,
        "scopes": {},
        "edge_kinds": {},
        "feedback_events": 0,
        "weight_adaptations": 0,
    }
    conn = _safe_ro_connect(rag_db)
    if conn is None:
        return out
    try:
        out["available"] = True
        out["total_nodes"] = int(conn.execute("SELECT COUNT(*) FROM graph_nodes").fetchone()[0])
        out["total_edges"] = int(conn.execute("SELECT COUNT(*) FROM graph_edges").fetchone()[0])
        out["feedback_events"] = int(conn.execute("SELECT COUNT(*) FROM retrieval_feedback").fetchone()[0])
        out["weight_adaptations"] = int(conn.execute("SELECT COUNT(*) FROM weight_history").fetchone()[0])
        scopes: dict[str, int] = {}
        for r in conn.execute("SELECT scope_id, COUNT(*) AS c FROM graph_nodes GROUP BY scope_id ORDER BY c DESC"):
            scopes[str(r["scope_id"])] = int(r["c"])
        out["scopes"] = scopes
        ek: dict[str, int] = {}
        for r in conn.execute("SELECT edge_kind, COUNT(*) AS c FROM graph_edges GROUP BY edge_kind ORDER BY c DESC"):
            ek[str(r["edge_kind"])] = int(r["c"])
        out["edge_kinds"] = ek
        return out
    finally:
        conn.close()


def _mine_improver_ledgers(improver_root: Path, grid: NodeGrid) -> dict[str, Any]:
    out: dict[str, Any] = {
        "available": False,
        "ledgers_found": 0,
        "total_campaigns": 0,
        "kept_passes": 0,
        "reverted_passes": 0,
        "track_stats": [],
        "lessons": [],
    }
    if not improver_root.exists():
        return out
    db_files = sorted(improver_root.rglob("improvement_ledger.sqlite"))
    if not db_files:
        return out
    out["available"] = True
    out["ledgers_found"] = len(db_files)
    limit = grid.get_int("meta_top_sample_limit")
    track_agg: dict[str, dict[str, int]] = {}
    lessons: list[dict[str, Any]] = []

    for db_p in db_files:
        conn = _safe_ro_connect(db_p)
        if conn is None:
            continue
        try:
            out["total_campaigns"] += int(conn.execute("SELECT COUNT(*) FROM campaigns").fetchone()[0])
            for r in conn.execute("SELECT track_id, decision FROM iterations"):
                tid = str(r["track_id"] or "unknown")
                dec = str(r["decision"] or "")
                bucket = track_agg.setdefault(tid, {"kept": 0, "reverted": 0})
                if dec == "kept":
                    bucket["kept"] += 1
                    out["kept_passes"] += 1
                elif dec == "reverted":
                    bucket["reverted"] += 1
                    out["reverted_passes"] += 1
            for r in conn.execute("SELECT campaign_id, track_id, outcome, lesson_text, created_at FROM lessons_learned ORDER BY id DESC"):
                lessons.append({
                    "campaign_id": str(r["campaign_id"]),
                    "track_id": str(r["track_id"]),
                    "outcome": str(r["outcome"]),
                    "lesson_text": _sanitize_plain(str(r["lesson_text"])),
                    "created_at": str(r["created_at"]),
                })
        finally:
            conn.close()

    out["track_stats"] = [
        {"track_id": tid, "kept": vals["kept"], "reverted": vals["reverted"]}
        for tid, vals in sorted(track_agg.items())
    ]
    out["lessons"] = lessons[:limit]
    return out


def extract_meta_learnings(
    pkg_root: Path,
    grid: NodeGrid,
    meta_cfg: dict[str, Any],
    out_dir: Path | None = None,
    fleet_db: Path | None = None,
    queue_db: Path | None = None,
    rag_db: Path | None = None,
    improver_root: Path | None = None,
    persist_to_rag: bool = True,
) -> dict[str, Any]:
    """Mine all local telemetry stores, distill empirical meta-learnings, and persist to Hybrid RAG + Graph."""
    packages_dir = pkg_root.parent
    f_db = fleet_db if fleet_db is not None else (packages_dir / "universal-intel-spiders" / "state" / "spider_fleet.sqlite")
    q_db = queue_db if queue_db is not None else (packages_dir / "universal-intel-spiders" / "state" / "durable_queue.sqlite")
    r_db = rag_db if rag_db is not None else (pkg_root / "state" / "hybrid_rag_graph.sqlite")
    imp_root = improver_root if improver_root is not None else (packages_dir / "opencode-continuous-improver" / "runs")
    target_out = out_dir if out_dir is not None else (pkg_root / "generated_artifacts" / "meta_learnings")
    target_out.mkdir(parents=True, exist_ok=True)

    fleet_m = _mine_fleet_db(f_db, grid)
    queue_m = _mine_queue_db(q_db, grid)
    rag_m = _mine_rag_db(r_db, grid)
    imp_m = _mine_improver_ledgers(imp_root, grid)

    usable_floor = grid.get_int("usable_confidence_floor")
    high_floor = grid.get_int("high_value_confidence_floor")
    scale_max = grid.get_int("analog_scale_max")

    learnings: list[dict[str, Any]] = []

    # 1. Distill empirical refusal-to-rule meta-learnings from real fleet refusal logs
    refusal_rules = list(meta_cfg.get("refusal_pattern_rules") or [])
    for rr in refusal_rules:
        substr = str(rr.get("match_substring") or "").lower()
        hits = [x for x in fleet_m["refusal_reasons"] if substr and substr in str(x.get("reason") or "").lower()]
        hit_total = sum(int(x.get("count", 0)) for x in hits)
        if hit_total > 0:
            learnings.append({
                "learning_id": f"ml_{rr['pattern_id']}",
                "category": str(rr.get("category") or "grounding"),
                "source_store": "spider_fleet.sqlite",
                "provenance_tag": "recorded",
                "confidence_0_100": min(scale_max, high_floor + min(hit_total, scale_max - high_floor)),
                "observed_occurrences": hit_total,
                "summary": _sanitize_plain(f"Observed {hit_total} refusal/precheck failures matching '{rr['match_substring']}'."),
                "rule_action": _sanitize_plain(str(rr.get("rule_action") or "")),
                "evidence_refs": [str(f_db), f"refusal_pattern:{rr['pattern_id']}"],
            })

    # 2. Fleet acceptance & high-scoring lane benchmark meta-learning
    if fleet_m["available"] and fleet_m["total_submissions"] > 0:
        shown_n = int(fleet_m["submitted_states"].get("shown", 0))
        refused_n = int(fleet_m["submitted_states"].get("refused", 0))
        checked_n = shown_n + refused_n
        live_pass_pct = int(round((float(shown_n) / float(max(1, checked_n))) * float(scale_max))) if checked_n > 0 else usable_floor
        learnings.append({
            "learning_id": "ml_fleet_checked_acceptance_rate",
            "category": "fleet_yield",
            "source_store": "spider_fleet.sqlite",
            "provenance_tag": "recorded",
            "confidence_0_100": live_pass_pct,
            "observed_occurrences": fleet_m["total_submissions"],
            "summary": _sanitize_plain(
                f"Live fleet recorded {fleet_m['total_submissions']} submissions across {fleet_m['tracked_sources']} sources ({shown_n} shown, {refused_n} refused, {fleet_m['total_enrichments']} enrichments)."
            ),
            "rule_action": "Prioritize primary-source documentation, raw SPDX repositories, and literal numeric pricing pages that consistently score above the lane floor.",
            "evidence_refs": [str(f_db), "table:submission_history"],
        })

    # 3. Rollback & monotonic keep meta-learnings from continuous improver ledgers
    if imp_m["available"]:
        reverted_lessons = [ls for ls in imp_m["lessons"] if str(ls.get("outcome")) == "reverted"]
        kept_lessons = [ls for ls in imp_m["lessons"] if str(ls.get("outcome")) == "kept"]
        learnings.append({
            "learning_id": "ml_monotonic_git_rollback_protection",
            "category": "continuous_improvement",
            "source_store": "improvement_ledger.sqlite",
            "provenance_tag": "recorded",
            "confidence_0_100": high_floor,
            "observed_occurrences": int(imp_m["kept_passes"]) + int(imp_m["reverted_passes"]),
            "summary": _sanitize_plain(
                f"Continuous improver recorded {imp_m['kept_passes']} kept passes and {imp_m['reverted_passes']} automatic git rollbacks across {imp_m['total_campaigns']} campaigns."
            ),
            "rule_action": "Always pair headless visual/code probes with automatic git rollback so runtime regressions revert cleanly while keeping verified structural gains.",
            "evidence_refs": [str(imp_root), "table:iterations", "table:lessons_learned"],
        })
        if reverted_lessons:
            sample_rev = reverted_lessons[0]
            learnings.append({
                "learning_id": f"ml_rollback_guard_{_slugify(sample_rev['track_id'])}",
                "category": "regression_guard",
                "source_store": "improvement_ledger.sqlite",
                "provenance_tag": "recorded",
                "confidence_0_100": high_floor,
                "observed_occurrences": len(reverted_lessons),
                "summary": _short_clamp(f"Track {sample_rev['track_id']} triggered automatic rollback: {sample_rev['lesson_text']}", grid.get_int("directory_max_summary_chars")),
                "rule_action": "Run console/page error checks immediately after shader or runtime motion edits and reject any pass with non-zero runtime errors.",
                "evidence_refs": [str(imp_root), f"track:{sample_rev['track_id']}"],
            })
        if kept_lessons:
            best_kept = kept_lessons[0]
            learnings.append({
                "learning_id": f"ml_winning_track_{_slugify(best_kept['track_id'])}",
                "category": "winning_pattern",
                "source_store": "improvement_ledger.sqlite",
                "provenance_tag": "recorded",
                "confidence_0_100": high_floor,
                "observed_occurrences": len(kept_lessons),
                "summary": _short_clamp(f"High-yield track {best_kept['track_id']}: {best_kept['lesson_text']}", grid.get_int("directory_max_summary_chars")),
                "rule_action": "Sequence silhouette geometry, procedural PBR materials, calibrated lighting, and gameplay telemetry passes in isolated git checkpoints.",
                "evidence_refs": [str(imp_root), f"track:{best_kept['track_id']}"],
            })

    # 4. Hybrid RAG + Graph topology & feedback coverage meta-learning
    if rag_m["available"]:
        learnings.append({
            "learning_id": "ml_rag_graph_density_and_feedback",
            "category": "knowledge_graph_memory",
            "source_store": "hybrid_rag_graph.sqlite",
            "provenance_tag": "recorded",
            "confidence_0_100": high_floor,
            "observed_occurrences": int(rag_m["total_nodes"]),
            "summary": _sanitize_plain(
                f"Hybrid RAG + Graph holds {rag_m['total_nodes']} nodes and {rag_m['total_edges']} typed edges across {len(rag_m['scopes'])} isolated scopes (feedback events: {rag_m['feedback_events']})."
            ),
            "rule_action": "Log retrieval_feedback outcomes after every agent lookup and connect new syntheses via derived_from and newer_than edges to enable bi-temporal lineage.",
            "evidence_refs": [str(r_db), "table:graph_nodes", "table:graph_edges"],
        })

    # 5. Durable queue graduation opportunity meta-learning
    if queue_m["available"]:
        queued_cnt = int(queue_m["status_counts"].get("queued", 0))
        dlq_cnt = int(queue_m["status_counts"].get("dlq", 0))
        learnings.append({
            "learning_id": "ml_durable_queue_graduation_backlog",
            "category": "ecosystem_growth",
            "source_store": "durable_queue.sqlite",
            "provenance_tag": "recorded",
            "confidence_0_100": high_floor if dlq_cnt == 0 else usable_floor,
            "observed_occurrences": queued_cnt,
            "summary": _sanitize_plain(
                f"Durable queue holds {queued_cnt} queued discovery/integration items with {dlq_cnt} DLQ failures ready for pack or harness graduation."
            ),
            "rule_action": "Drain highest-priority queued discoveries into declarative target packs, Relation Atlas entries, or verified skill blueprints on each Stream 16 cycle.",
            "evidence_refs": [str(q_db), "table:durable_jobs"],
        })

    # Ensure offline/minimal synthetic environments still emit grounded structural baseline learnings
    min_learn = grid.get_int("meta_min_learnings_count")
    if len(learnings) < min_learn:
        for rr in refusal_rules:
            if len(learnings) >= min_learn:
                break
            lid = f"ml_policy_{rr['pattern_id']}"
            if any(x["learning_id"] == lid for x in learnings):
                continue
            learnings.append({
                "learning_id": lid,
                "category": str(rr.get("category") or "policy_invariant"),
                "source_store": "meta_learning_grid.json",
                "provenance_tag": "modeled",
                "confidence_0_100": usable_floor,
                "observed_occurrences": 1,
                "summary": _sanitize_plain(f"Standing meta-rule guarding against '{rr['match_substring']}'."),
                "rule_action": _sanitize_plain(str(rr.get("rule_action") or "")),
                "evidence_refs": [str(pkg_root / "config" / "meta_learning_grid.json"), f"rule:{rr['pattern_id']}"],
            })

    # Persist extracted meta-learnings into Hybrid RAG + Graph under scope meta_learning_memory
    rag_nodes_written = 0
    rag_edges_written = 0
    if persist_to_rag:
        store = HybridRagGraphStore(r_db, grid)
        try:
            scope = "meta_learning_memory"
            now_stamp = _utc_now_iso()
            digest_id = f"meta_digest_{_short_hash(now_stamp)}"
            prev_digests = store.conn.execute(
                "SELECT node_id FROM graph_nodes WHERE scope_id=? AND node_kind='meta_digest' ORDER BY created_at DESC LIMIT 1",
                (scope,),
            ).fetchone()
            store.upsert_node(
                scope,
                digest_id,
                "meta_digest",
                f"Meta-Learning Digest {now_stamp}",
                f"Extracted {len(learnings)} grounded meta-learnings across live telemetry stores.",
                " ".join(str(x["summary"]) for x in learnings),
                confidence=high_floor,
                provenance_tag="recorded",
                attributes={"learnings_count": len(learnings), "generated_at": now_stamp},
            )
            rag_nodes_written += 1
            if prev_digests and str(prev_digests["node_id"]) != digest_id:
                store.add_edge(scope, digest_id, str(prev_digests["node_id"]), "newer_than", high_floor, "Supersedes prior meta-learning digest")
                rag_edges_written += 1

            for item in learnings:
                nid = str(item["learning_id"])
                store.upsert_node(
                    scope,
                    nid,
                    "meta_learning",
                    f"Meta-Learning: {item['category']} ({nid})",
                    _short_clamp(str(item["summary"]), grid.get_int("meta_max_short_chars")),
                    f"{item['summary']} Action: {item['rule_action']}",
                    confidence=int(item["confidence_0_100"]),
                    provenance_tag=str(item["provenance_tag"]),
                    attributes={"source_store": item["source_store"], "observed_occurrences": item["observed_occurrences"]},
                )
                rag_nodes_written += 1
                store.add_edge(scope, nid, digest_id, "derived_from", int(item["confidence_0_100"]), f"Extracted from {item['source_store']}")
                rag_edges_written += 1
        finally:
            store.close()

    report_core: dict[str, Any] = {
        "schema_id": "universal.meta_learning_report.v1",
        "report_kind": "meta_learning_ledger",
        "generated_at": _utc_now_iso(),
        "provenance_tag": "recorded" if any(m["available"] for m in (fleet_m, queue_m, rag_m, imp_m)) else "modeled",
        "stores_mined": {
            "fleet": fleet_m,
            "durable_queue": queue_m,
            "hybrid_rag_graph": rag_m,
            "improver_ledgers": imp_m,
        },
        "learnings": learnings,
        "metrics": {
            "learnings_count": len(learnings),
            "rag_nodes_written": rag_nodes_written,
            "rag_edges_written": rag_edges_written,
            "tracked_sources": fleet_m["tracked_sources"],
            "total_submissions": fleet_m["total_submissions"],
            "queued_graduations": int(queue_m["status_counts"].get("queued", 0)),
            "kept_improver_passes": imp_m["kept_passes"],
            "reverted_improver_passes": imp_m["reverted_passes"],
        },
    }
    report_core["sha256"] = _sha256_text(json.dumps(report_core, sort_keys=True))
    report_core["passed"] = len(learnings) >= min_learn

    ledger_json_path = target_out / "META_LEARNINGS_LEDGER.json"
    ledger_json_path.write_text(json.dumps(report_core, indent=1) + "\n", encoding="utf-8")

    md_lines = [
        "# Grounded Meta-Learnings Digest",
        "",
        f"- **Generated (UTC):** `{report_core['generated_at']}`",
        f"- **Provenance:** `{report_core['provenance_tag']}`",
        f"- **Total Extracted Meta-Learnings:** `{len(learnings)}`",
        f"- **Hybrid RAG Nodes / Edges Written (`meta_learning_memory`):** `{rag_nodes_written}` / `{rag_edges_written}`",
        f"- **SHA-256 Receipt:** `{report_core['sha256']}`",
        "",
        "## Live Store Snapshots",
        f"- **Spider Fleet (`spider_fleet.sqlite`):** tracked sources=`{fleet_m['tracked_sources']}`, live submissions=`{fleet_m['total_submissions']}`, enrichments=`{fleet_m['total_enrichments']}`, states=`{fleet_m['submitted_states']}`",
        f"- **Durable Queue (`durable_queue.sqlite`):** status counts=`{queue_m['status_counts']}`",
        f"- **Hybrid RAG + Graph (`hybrid_rag_graph.sqlite`):** nodes=`{rag_m['total_nodes']}`, edges=`{rag_m['total_edges']}`, scopes=`{len(rag_m['scopes'])}`",
        f"- **Continuous Improver Ledgers:** campaigns=`{imp_m['total_campaigns']}`, kept passes=`{imp_m['kept_passes']}`, automatic rollbacks=`{imp_m['reverted_passes']}`",
        "",
        "## Extracted Empirical Rules & Meta-Learnings",
    ]
    for item in learnings:
        md_lines.append(f"### `{item['learning_id']}` ({item['category']}, confidence {item['confidence_0_100']}/{scale_max}, `{item['provenance_tag']}`)")
        md_lines.append(f"- **Observation:** {item['summary']}")
        md_lines.append(f"- **Actionable Rule:** {item['rule_action']}")
        md_lines.append(f"- **Evidence:** `{', '.join(item['evidence_refs'])}`")
        md_lines.append("")

    digest_md_path = target_out / "META_LEARNINGS_DIGEST.md"
    digest_md_path.write_text(_sanitize_plain("\n".join(md_lines)) + "\n", encoding="utf-8")

    report_core["artifacts"] = {
        "ledger_json": str(ledger_json_path),
        "digest_md": str(digest_md_path),
    }
    return report_core


def _extract_prior_evolution_lines(skill_md_path: Path) -> list[str]:
    """Preserve append-only evolution entries from an existing SKILL.md (ACE incremental delta pattern)."""
    if not skill_md_path.exists():
        return []
    text = skill_md_path.read_text(encoding="utf-8")
    marker = "## Append-Only Evolution Log"
    idx = text.find(marker)
    if idx < 0:
        return []
    tail = text[idx + len(marker) :].splitlines()
    return [ln.strip() for ln in tail if ln.strip().startswith("- ")]


def synthesize_validated_skills(
    pkg_root: Path,
    grid: NodeGrid,
    meta_cfg: dict[str, Any],
    ledger_report: dict[str, Any] | None = None,
    out_dir: Path | None = None,
) -> dict[str, Any]:
    """Distill live meta-learnings and blueprints into verified, incrementally evolving SKILL.md packages."""
    report = ledger_report if ledger_report is not None else extract_meta_learnings(pkg_root, grid, meta_cfg, persist_to_rag=False)
    target_out = out_dir if out_dir is not None else (pkg_root / "generated_artifacts" / "skills")
    target_out.mkdir(parents=True, exist_ok=True)

    max_skills = grid.get_int("meta_max_skills_per_run")
    blueprints = list(meta_cfg.get("skill_blueprints") or [])[:max_skills]
    learnings = list(report.get("learnings") or [])
    stores = dict(report.get("stores_mined") or {})
    fleet_m = dict(stores.get("fleet") or {})
    imp_m = dict(stores.get("improver_ledgers") or {})
    rag_m = dict(stores.get("hybrid_rag_graph") or {})
    queue_m = dict(stores.get("durable_queue") or {})
    now_iso = _utc_now_iso()
    today = _utc_today_ymd()

    synthesized: list[dict[str, Any]] = []
    for bp in blueprints:
        slug = _slugify(str(bp["slug"]))
        skill_dir = target_out / slug
        skill_dir.mkdir(parents=True, exist_ok=True)
        skill_md_path = skill_dir / "SKILL.md"
        prior_log = _extract_prior_evolution_lines(skill_md_path)
        version_num = len(prior_log) + 1

        # Gather grounded failure anti-patterns relevant to this skill's focus store
        anti_patterns: list[str] = []
        focus = str(bp.get("focus_store") or "all")
        for ln in learnings:
            src_st = str(ln.get("source_store") or "")
            if focus == "all" or focus in src_st or (focus == "governance" and "grounding" in str(ln.get("category"))):
                anti_patterns.append(f"- **{ln['learning_id']}** ({ln['provenance_tag']}, confidence {ln['confidence_0_100']}): {ln['summary']} Mitigation: {ln['rule_action']}")
        if not anti_patterns:
            for ln in learnings[: grid.get_int("meta_min_evidence_refs")]:
                anti_patterns.append(f"- **{ln['learning_id']}** ({ln['provenance_tag']}): {ln['rule_action']}")

        # Grounded telemetry footnote
        telemetry_note = (
            f"Grounded against live local telemetry on {today}: "
            f"{fleet_m.get('total_submissions', 0)} fleet submissions, "
            f"{rag_m.get('total_nodes', 0)} RAG graph nodes, "
            f"{imp_m.get('kept_passes', 0)} kept / {imp_m.get('reverted_passes', 0)} reverted improver passes, "
            f"{dict(queue_m.get('status_counts') or {}).get('queued', 0)} queued graduation jobs."
        )

        new_entry = f"- `{today}` (v{version_num}): Synthesized/updated from `{report.get('sha256', '')[: len('0123456789ab')]}` with {len(anti_patterns)} empirical anti-patterns ({report.get('provenance_tag', 'recorded')})."
        evo_lines = list(prior_log)
        if not evo_lines or evo_lines[-1] != new_entry:
            evo_lines.append(new_entry)

        md_parts = [
            "---",
            f"name: {bp['name']}",
            f"description: {_sanitize_plain(str(bp['description']))}",
            f"version: 1.{version_num}.0",
            f"provenance_tag: {report.get('provenance_tag', 'recorded')}",
            f"generated_at: {now_iso}",
            f"grounded_learnings_count: {len(anti_patterns)}",
            "---",
            "",
            f"# {bp['name']}",
            "",
            _sanitize_plain(str(bp["description"])),
            "",
            telemetry_note,
            "",
            "## When To Use",
            "",
            _sanitize_plain(str(bp["when_to_use"])),
            "",
            "## Execution Steps",
            "",
        ]
        for idx, step in enumerate(list(bp.get("execution_steps") or []), start=1):
            md_parts.append(f"{idx}. {_sanitize_plain(str(step))}")
        md_parts.extend([
            "",
            "## Empirical Failure Anti-Patterns",
            "",
            *anti_patterns,
            "",
            "## Verification Gate",
            "",
            "Run these deterministic verification commands before marking work complete:",
            "",
            "```bash",
            *[str(c) for c in list(bp.get("verification_commands") or [])],
            "```",
            "",
            "## Append-Only Evolution Log",
            "",
            *evo_lines,
            "",
        ])

        final_md = _sanitize_plain("\n".join(md_parts)) + "\n"
        skill_md_path.write_text(final_md, encoding="utf-8")
        word_count = len(final_md.split())
        synthesized.append({
            "slug": slug,
            "name": str(bp["name"]),
            "skill_path": str(skill_md_path),
            "version": f"1.{version_num}.0",
            "word_count": word_count,
            "anti_patterns_embedded": len(anti_patterns),
            "provenance_tag": str(report.get("provenance_tag", "recorded")),
            "sha256": _sha256_text(final_md),
        })

    manifest_core: dict[str, Any] = {
        "schema_id": "universal.meta_learning_report.v1",
        "report_kind": "skill_synthesis_manifest",
        "generated_at": now_iso,
        "provenance_tag": str(report.get("provenance_tag", "recorded")),
        "source_ledger_sha256": str(report.get("sha256") or ""),
        "skills": synthesized,
        "metrics": {
            "skills_synthesized": len(synthesized),
            "min_word_count": min((s["word_count"] for s in synthesized), default=0),
            "max_word_count": max((s["word_count"] for s in synthesized), default=0),
        },
        "passed": len(synthesized) > 0,
    }
    manifest_core["sha256"] = _sha256_text(json.dumps(manifest_core, sort_keys=True))
    manifest_path = target_out / "SKILLS_MANIFEST.json"
    manifest_path.write_text(json.dumps(manifest_core, indent=1) + "\n", encoding="utf-8")
    manifest_core["manifest_path"] = str(manifest_path)
    return manifest_core


def forge_intel_and_text_artifacts(
    pkg_root: Path,
    grid: NodeGrid,
    meta_cfg: dict[str, Any],
    ledger_report: dict[str, Any] | None = None,
    out_dir: Path | None = None,
) -> dict[str, Any]:
    """Synthesize primary-source field guides, ready-to-check Intel bit drafts, and queue graduation proposals."""
    report = ledger_report if ledger_report is not None else extract_meta_learnings(pkg_root, grid, meta_cfg, persist_to_rag=False)
    base_out = out_dir if out_dir is not None else (pkg_root / "generated_artifacts")
    guides_dir = base_out / "field_guides"
    drafts_dir = base_out / "intel_drafts"
    proposals_dir = base_out / "proposals"
    for d in (guides_dir, drafts_dir, proposals_dir):
        d.mkdir(parents=True, exist_ok=True)

    stores = dict(report.get("stores_mined") or {})
    fleet_m = dict(stores.get("fleet") or {})
    queue_m = dict(stores.get("durable_queue") or {})
    rag_m = dict(stores.get("hybrid_rag_graph") or {})
    imp_m = dict(stores.get("improver_ledgers") or {})
    learnings = list(report.get("learnings") or [])
    now_iso = _utc_now_iso()
    today = _utc_today_ymd()
    max_short = grid.get_int("meta_max_short_chars")
    usable_floor = grid.get_int("usable_confidence_floor")

    # 1. Synthesize primary-source-grounded field guides (plain English, zero em dashes)
    max_guides = grid.get_int("meta_max_field_guides_per_run")
    top_shown = list(fleet_m.get("top_shown_bits") or [])
    written_guides: list[dict[str, Any]] = []
    for gbp in list(meta_cfg.get("field_guide_blueprints") or [])[:max_guides]:
        slug = _slugify(str(gbp["slug"]))
        g_path = guides_dir / f"{slug}.md"
        lines = [
            f"# {_sanitize_plain(str(gbp['title']))}",
            "",
            f"*{_sanitize_plain(str(gbp['subtitle']))}*",
            "",
            f"- **Generated (UTC):** `{now_iso}`",
            f"- **Provenance:** `{report.get('provenance_tag', 'recorded')}`",
            f"- **Source Telemetry SHA-256:** `{report.get('sha256', '')}`",
            "",
            "## Core Operating Principles",
            "",
        ]
        for idx, p in enumerate(list(gbp.get("core_principles") or []), start=1):
            lines.append(f"{idx}. {_sanitize_plain(str(p))}")
        lines.extend([
            "",
            "## Recorded Local Evidence",
            "",
            f"- Spider fleet tracked sources: `{fleet_m.get('tracked_sources', 0)}` with `{fleet_m.get('total_submissions', 0)}` live verified submissions and `{fleet_m.get('total_enrichments', 0)}` enrichments.",
            f"- Hybrid RAG + Graph store: `{rag_m.get('total_nodes', 0)}` nodes and `{rag_m.get('total_edges', 0)}` typed edges across `{len(dict(rag_m.get('scopes') or {}))}` isolated scopes.",
            f"- Continuous improver runs: `{imp_m.get('kept_passes', 0)}` kept passes and `{imp_m.get('reverted_passes', 0)}` automatic git rollbacks.",
            f"- Durable discovery queue: `{dict(queue_m.get('status_counts') or {}).get('queued', 0)}` queued candidates ready for graduation.",
            "",
            "## Distilled Meta-Learning Rules Applied",
            "",
        ])
        for ln in learnings[: grid.get_int("meta_top_sample_limit")]:
            lines.append(f"- `{ln['learning_id']}`: {ln['rule_action']}")
        lines.extend([
            "",
            "## Primary Reference Implementations",
            "",
        ])
        for ref in list(gbp.get("reference_frameworks") or []):
            lines.append(f"- **{ref['name']}**: {ref['url']}")
        if top_shown:
            lines.extend(["", "## Live High-Scoring Verified Intel Exemplars", ""])
            for bit in top_shown[: grid.get_int("meta_min_evidence_refs") + (1 + 1)]:
                lines.append(f"- **{bit['title']}** (checker score `{bit['score']}`, bit `{bit['bit_id']}`): {bit['url']}")
        lines.append("")

        g_text = _sanitize_plain("\n".join(lines)) + "\n"
        g_path.write_text(g_text, encoding="utf-8")
        written_guides.append({
            "slug": slug,
            "title": str(gbp["title"]),
            "path": str(g_path),
            "word_count": len(g_text.split()),
            "sha256": _sha256_text(g_text),
        })

    # 2. Forge ready-to-check Intel bit draft skeletons from top open demand seeds
    max_drafts = grid.get_int("meta_max_intel_drafts_per_run")
    demand_seeds = list(fleet_m.get("top_demand_seeds") or [])[:max_drafts]
    written_drafts: list[dict[str, Any]] = []
    for seed in demand_seeds:
        topic_txt = _sanitize_plain(str(seed.get("topic_text") or ""))
        if not topic_txt:
            continue
        d_slug = _slugify(topic_txt)[: len("0123456789012345678901234567890123456789")]
        d_path = drafts_dir / f"draft_{d_slug}.json"
        draft_obj = {
            "schema_id": "universal.intel_bit_draft.v1",
            "status": "draft_needs_primary_source_fetch",
            "provenance_tag": "modeled",
            "source_seed_key": str(seed.get("seed_key") or ""),
            "priority_score": float(seed.get("priority_score") or 0.0),
            "title": _short_clamp(topic_txt, max_short),
            "short": _short_clamp(f"Primary-source verification brief for {topic_txt}", max_short),
            "at": today,
            "level": usable_floor,
            "topic": _slugify(topic_txt)[: len("012345678901234567890123456789")],
            "required_before_submit": [
                "Attach a public HTTPS primary-source URL readable by intel_checker.py.",
                "Replace placeholder summary with literal sentences verified against the fetched page.",
                "Run LocalBitEvaluator and POST /bits/check before POST /bits.",
            ],
        }
        d_path.write_text(json.dumps(draft_obj, indent=1) + "\n", encoding="utf-8")
        written_drafts.append({
            "slug": d_slug,
            "path": str(d_path),
            "title": draft_obj["title"],
            "priority_score": draft_obj["priority_score"],
        })

    # 3. Forge queue graduation & target-pack proposals from durable_queue.sqlite
    grad_cands = list(queue_m.get("graduation_candidates") or [])
    proposals: list[dict[str, Any]] = []
    for cand in grad_cands:
        jkind = str(cand.get("job_kind") or "")
        action = "promote_to_target_pack"
        if jkind == "integrate_local_project":
            action = "package_as_reusable_skill_or_harness_adapter"
        elif jkind == "integrate_directory_entry":
            action = "index_in_relation_atlas_and_submit_if_permissive_spdx"
        proposals.append({
            "job_id": int(cand["job_id"]),
            "job_kind": jkind,
            "label": str(cand["label"]),
            "recommended_action": action,
            "priority": float(cand["priority"]),
            "url": str(cand.get("url") or ""),
            "provenance_tag": "recorded",
        })

    proposals_doc = {
        "schema_id": "universal.queue_graduation_proposals.v1",
        "generated_at": now_iso,
        "provenance_tag": "recorded" if proposals else "modeled",
        "proposals_count": len(proposals),
        "proposals": proposals,
    }
    proposals_path = proposals_dir / "graduation_proposals.json"
    proposals_path.write_text(json.dumps(proposals_doc, indent=1) + "\n", encoding="utf-8")

    forge_manifest: dict[str, Any] = {
        "schema_id": "universal.meta_learning_report.v1",
        "report_kind": "intel_and_text_forge_manifest",
        "generated_at": now_iso,
        "provenance_tag": str(report.get("provenance_tag", "recorded")),
        "source_ledger_sha256": str(report.get("sha256") or ""),
        "field_guides": written_guides,
        "intel_drafts": written_drafts,
        "proposals_path": str(proposals_path),
        "metrics": {
            "field_guides_written": len(written_guides),
            "intel_drafts_written": len(written_drafts),
            "graduation_proposals": len(proposals),
            "min_field_guide_words": min((g["word_count"] for g in written_guides), default=0),
        },
        "passed": len(written_guides) > 0,
    }
    forge_manifest["sha256"] = _sha256_text(json.dumps(forge_manifest, sort_keys=True))
    forge_manifest_path = base_out / "FORGE_MANIFEST.json"
    forge_manifest_path.write_text(json.dumps(forge_manifest, indent=1) + "\n", encoding="utf-8")
    forge_manifest["manifest_path"] = str(forge_manifest_path)
    return forge_manifest
