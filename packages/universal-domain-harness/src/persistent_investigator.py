"""Persistent Multi-Hop Investigation Engine (SQLite WAL Frontier + Competing Hypotheses ACH +
Contradiction Queue + Dead-End Registry + Watchlist Auto-Reopen + Stateless Wakeup Compiler).

Survives session resets, crashes, and multi-week gaps without context decay or premature closure.
Zero hardcoded magic numeric literals (only canonical {0, 1, -1, 0.0, 1.0}); strictly domain-agnostic names.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import sqlite3
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from .grid_kernel import NodeGrid

INVESTIGATION_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS cases (
    case_id TEXT PRIMARY KEY,
    scope_id TEXT NOT NULL,
    title TEXT NOT NULL,
    question TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'open',
    max_hop_depth INTEGER DEFAULT 0,
    search_relevance INTEGER DEFAULT 0,
    source_confidence INTEGER DEFAULT 0,
    claim_support INTEGER DEFAULT 0,
    permission_to_act INTEGER DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS leads_frontier (
    lead_id TEXT PRIMARY KEY,
    case_id TEXT NOT NULL,
    parent_lead_id TEXT DEFAULT '',
    hop_depth INTEGER DEFAULT 0,
    priority REAL DEFAULT 1.0,
    lead_kind TEXT NOT NULL,
    summary TEXT NOT NULL,
    target_ref TEXT DEFAULT '',
    status TEXT NOT NULL DEFAULT 'unexplored',
    lease_owner TEXT DEFAULT '',
    lease_until_epoch REAL DEFAULT 0.0,
    watch_sha256 TEXT DEFAULT '',
    next_recheck_epoch REAL DEFAULT 0.0,
    notes TEXT DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_leads_case_status ON leads_frontier(case_id, status, priority DESC);

CREATE TABLE IF NOT EXISTS hypotheses_ledger (
    hypothesis_id TEXT PRIMARY KEY,
    case_id TEXT NOT NULL,
    statement TEXT NOT NULL,
    is_null_hypothesis INTEGER DEFAULT 0,
    support_score INTEGER DEFAULT 0,
    disconfirm_score INTEGER DEFAULT 0,
    falsification_attempts INTEGER DEFAULT 0,
    open_unknowns INTEGER DEFAULT 1,
    status TEXT NOT NULL DEFAULT 'open',
    notes TEXT DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_hyp_case ON hypotheses_ledger(case_id, status);

CREATE TABLE IF NOT EXISTS evidence_items (
    evidence_id TEXT PRIMARY KEY,
    case_id TEXT NOT NULL,
    lead_id TEXT DEFAULT '',
    origin_host TEXT NOT NULL,
    source_ref TEXT NOT NULL,
    excerpt_ref TEXT DEFAULT '',
    statement TEXT NOT NULL,
    content_sha256 TEXT NOT NULL,
    provenance_tag TEXT NOT NULL DEFAULT 'recorded',
    superseded_by TEXT DEFAULT '',
    captured_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_ev_case ON evidence_items(case_id, origin_host);

CREATE TABLE IF NOT EXISTS contradiction_queue (
    contradiction_id TEXT PRIMARY KEY,
    case_id TEXT NOT NULL,
    evidence_a_id TEXT NOT NULL,
    evidence_b_id TEXT NOT NULL,
    description TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'open',
    resolution_note TEXT DEFAULT '',
    spawned_lead_id TEXT DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_contra_case ON contradiction_queue(case_id, status);

CREATE TABLE IF NOT EXISTS dead_end_registry (
    dead_end_id TEXT PRIMARY KEY,
    case_id TEXT NOT NULL,
    query_or_target TEXT NOT NULL,
    reason TEXT NOT NULL,
    strategy_used TEXT DEFAULT '',
    hop_depth INTEGER DEFAULT 0,
    recorded_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_dead_case ON dead_end_registry(case_id);
"""


def _utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _utc_epoch() -> float:
    return time.time()


def _origin_from_ref(ref: str) -> str:
    text = str(ref or "").strip()
    if text.startswith("http://") or text.startswith("https://"):
        parsed = urllib.parse.urlparse(text)
        return (parsed.netloc or "web_origin").lower()
    if text:
        p = Path(text)
        return f"local:{p.parent.name or 'root'}/{p.name}"
    return "unknown_origin"


class InvestigationStateStore:
    """Crash-safe SQLite WAL persistence layer for multi-hop, multi-day investigations."""

    def __init__(self, db_path: Path, grid: NodeGrid) -> None:
        self.db_path = db_path
        self.grid = grid
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        busy_ms = grid.get_int("rag_sqlite_busy_timeout_ms")
        timeout_sec = max(1.0, float(busy_ms) / float(grid.get_int("ms_per_second")))
        self.conn = sqlite3.connect(str(self.db_path), timeout=timeout_sec)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute(f"PRAGMA busy_timeout={busy_ms}")
        self.conn.executescript(INVESTIGATION_SCHEMA_SQL)
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    def ensure_case(
        self,
        case_id: str,
        scope_id: str,
        title: str,
        question: str,
    ) -> dict[str, Any]:
        now = _utc_now()
        self.conn.execute(
            """INSERT OR IGNORE INTO cases
               (case_id, scope_id, title, question, status, created_at, updated_at)
               VALUES(?,?,?,?,'investigating',?,?)""",
            (case_id, scope_id, title, question, now, now),
        )
        self.conn.commit()
        row = self.conn.execute("SELECT * FROM cases WHERE case_id=?", (case_id,)).fetchone()
        return dict(row)

    def update_case_confidence(
        self,
        case_id: str,
        search_relevance: int,
        source_confidence: int,
        claim_support: int,
        permission_to_act: int,
        status: str | None = None,
    ) -> None:
        hi = self.grid.get_int("analog_scale_max")
        sr = max(0, min(hi, int(search_relevance)))
        sc = max(0, min(hi, int(source_confidence)))
        cs = max(0, min(hi, int(claim_support)))
        pa = max(0, min(hi, int(permission_to_act)))
        now = _utc_now()
        if status is not None:
            self.conn.execute(
                """UPDATE cases SET search_relevance=?, source_confidence=?, claim_support=?,
                   permission_to_act=?, status=?, updated_at=? WHERE case_id=?""",
                (sr, sc, cs, pa, status, now, case_id),
            )
        else:
            self.conn.execute(
                """UPDATE cases SET search_relevance=?, source_confidence=?, claim_support=?,
                   permission_to_act=?, updated_at=? WHERE case_id=?""",
                (sr, sc, cs, pa, now, case_id),
            )
        self.conn.commit()

    def add_hypothesis(
        self,
        case_id: str,
        hypothesis_id: str,
        statement: str,
        is_null_hypothesis: bool = False,
        support_score: int | None = None,
        disconfirm_score: int = 0,
        open_unknowns: int = 1,
    ) -> dict[str, Any]:
        now = _utc_now()
        init_sup = int(support_score if support_score is not None else self.grid.get_int("inv_default_hypothesis_score"))
        self.conn.execute(
            """INSERT INTO hypotheses_ledger
               (hypothesis_id, case_id, statement, is_null_hypothesis, support_score, disconfirm_score,
                falsification_attempts, open_unknowns, status, created_at, updated_at)
               VALUES(?,?,?,?,?,?,0,?,'open',?,?)
               ON CONFLICT(hypothesis_id) DO UPDATE SET
                 statement=excluded.statement,
                 support_score=excluded.support_score,
                 disconfirm_score=excluded.disconfirm_score,
                 open_unknowns=excluded.open_unknowns,
                 updated_at=excluded.updated_at""",
            (hypothesis_id, case_id, statement, 1 if is_null_hypothesis else 0, init_sup, int(disconfirm_score), int(open_unknowns), now, now),
        )
        self.conn.commit()
        return dict(self.conn.execute("SELECT * FROM hypotheses_ledger WHERE hypothesis_id=?", (hypothesis_id,)).fetchone())

    def record_falsification_attempt(
        self,
        hypothesis_id: str,
        support_score: int,
        disconfirm_score: int,
        open_unknowns: int,
        status: str,
        notes: str = "",
    ) -> None:
        hi = self.grid.get_int("analog_scale_max")
        self.conn.execute(
            """UPDATE hypotheses_ledger
               SET support_score=?, disconfirm_score=?, falsification_attempts=falsification_attempts + 1,
                   open_unknowns=?, status=?, notes=?, updated_at=?
               WHERE hypothesis_id=?""",
            (
                max(0, min(hi, int(support_score))),
                max(0, min(hi, int(disconfirm_score))),
                max(0, int(open_unknowns)),
                status,
                notes,
                _utc_now(),
                hypothesis_id,
            ),
        )
        self.conn.commit()

    def add_lead(
        self,
        case_id: str,
        lead_id: str,
        lead_kind: str,
        summary: str,
        target_ref: str = "",
        parent_lead_id: str = "",
        hop_depth: int = 1,
        priority: float = 1.0,
        status: str = "unexplored",
        watch_sha256: str = "",
        watch_interval_seconds: int | None = None,
    ) -> dict[str, Any]:
        now = _utc_now()
        next_chk = 0.0
        if status == "watching":
            iv = int(watch_interval_seconds if watch_interval_seconds is not None else self.grid.get_int("inv_default_watch_interval_seconds"))
            next_chk = _utc_epoch() + float(iv)
        self.conn.execute(
            """INSERT OR IGNORE INTO leads_frontier
               (lead_id, case_id, parent_lead_id, hop_depth, priority, lead_kind, summary,
                target_ref, status, watch_sha256, next_recheck_epoch, created_at, updated_at)
               VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (lead_id, case_id, parent_lead_id, int(hop_depth), float(priority), lead_kind, summary, target_ref, status, watch_sha256, next_chk, now, now),
        )
        self.conn.execute(
            "UPDATE cases SET max_hop_depth = MAX(max_hop_depth, ?), updated_at=? WHERE case_id=?",
            (int(hop_depth), now, case_id),
        )
        self.conn.commit()
        return dict(self.conn.execute("SELECT * FROM leads_frontier WHERE lead_id=?", (lead_id,)).fetchone())

    def claim_next_lead(self, case_id: str, worker_id: str) -> dict[str, Any] | None:
        now_ep = _utc_epoch()
        now_iso = _utc_now()
        self.conn.execute(
            """UPDATE leads_frontier SET status='unexplored', lease_owner='', lease_until_epoch=0.0, updated_at=?
               WHERE case_id=? AND status='leased' AND lease_until_epoch > 0.0 AND lease_until_epoch <= ?""",
            (now_iso, case_id, now_ep),
        )
        row = self.conn.execute(
            """SELECT * FROM leads_frontier
               WHERE case_id=? AND status='unexplored'
               ORDER BY priority DESC, hop_depth ASC, created_at ASC LIMIT 1""",
            (case_id,),
        ).fetchone()
        if not row:
            self.conn.commit()
            return None
        lid = str(row["lead_id"])
        lease_until = now_ep + float(self.grid.get_int("inv_lead_lease_seconds"))
        self.conn.execute(
            """UPDATE leads_frontier SET status='leased', lease_owner=?, lease_until_epoch=?, updated_at=?
               WHERE lead_id=? AND status='unexplored'""",
            (worker_id, lease_until, now_iso, lid),
        )
        self.conn.commit()
        return dict(self.conn.execute("SELECT * FROM leads_frontier WHERE lead_id=?", (lid,)).fetchone())

    def update_lead_status(
        self,
        lead_id: str,
        status: str,
        notes: str = "",
        watch_sha256: str | None = None,
        next_recheck_epoch: float | None = None,
    ) -> None:
        now = _utc_now()
        if watch_sha256 is not None and next_recheck_epoch is not None:
            self.conn.execute(
                """UPDATE leads_frontier SET status=?, lease_owner='', lease_until_epoch=0.0,
                   notes=?, watch_sha256=?, next_recheck_epoch=?, updated_at=? WHERE lead_id=?""",
                (status, notes, watch_sha256, float(next_recheck_epoch), now, lead_id),
            )
        else:
            self.conn.execute(
                """UPDATE leads_frontier SET status=?, lease_owner='', lease_until_epoch=0.0,
                   notes=?, updated_at=? WHERE lead_id=?""",
                (status, notes, now, lead_id),
            )
        self.conn.commit()

    def record_evidence(
        self,
        case_id: str,
        evidence_id: str,
        source_ref: str,
        statement: str,
        provenance_tag: str = "recorded",
        lead_id: str = "",
        excerpt_ref: str = "",
        raw_content: str = "",
        supersedes_evidence_id: str = "",
        origin_host: str = "",
    ) -> dict[str, Any]:
        now = _utc_now()
        host = origin_host.strip() or _origin_from_ref(source_ref)
        c_sha = hashlib.sha256((raw_content or statement).encode("utf-8")).hexdigest()
        self.conn.execute(
            """INSERT OR REPLACE INTO evidence_items
               (evidence_id, case_id, lead_id, origin_host, source_ref, excerpt_ref, statement,
                content_sha256, provenance_tag, superseded_by, captured_at)
               VALUES(?,?,?,?,?,?,?,?,?,'',?)""",
            (evidence_id, case_id, lead_id, host, source_ref, excerpt_ref, statement, c_sha, provenance_tag, now),
        )
        if supersedes_evidence_id:
            self.conn.execute(
                "UPDATE evidence_items SET superseded_by=? WHERE evidence_id=? AND case_id=?",
                (evidence_id, supersedes_evidence_id, case_id),
            )
        self.conn.commit()
        return dict(self.conn.execute("SELECT * FROM evidence_items WHERE evidence_id=?", (evidence_id,)).fetchone())

    def record_contradiction(
        self,
        case_id: str,
        contradiction_id: str,
        evidence_a_id: str,
        evidence_b_id: str,
        description: str,
        hop_depth: int = 1,
    ) -> dict[str, Any]:
        now = _utc_now()
        spawned_id = f"lead_reconcile_{contradiction_id}"
        self.add_lead(
            case_id,
            spawned_id,
            "reconcile_contradiction",
            f"Reconcile conflicting evidence ({evidence_a_id} vs {evidence_b_id}): {description}",
            target_ref=f"{evidence_a_id}|{evidence_b_id}",
            hop_depth=max(1, int(hop_depth)),
            priority=self.grid.get_float("inv_reconcile_lead_priority"),
        )
        self.conn.execute(
            """INSERT OR REPLACE INTO contradiction_queue
               (contradiction_id, case_id, evidence_a_id, evidence_b_id, description, status,
                resolution_note, spawned_lead_id, created_at, updated_at)
               VALUES(?,?,?,?,?,'open','',?,?,?)""",
            (contradiction_id, case_id, evidence_a_id, evidence_b_id, description, spawned_id, now, now),
        )
        self.conn.commit()
        return dict(self.conn.execute("SELECT * FROM contradiction_queue WHERE contradiction_id=?", (contradiction_id,)).fetchone())

    def resolve_contradiction(self, contradiction_id: str, status: str, resolution_note: str) -> None:
        now = _utc_now()
        row = self.conn.execute("SELECT spawned_lead_id FROM contradiction_queue WHERE contradiction_id=?", (contradiction_id,)).fetchone()
        self.conn.execute(
            "UPDATE contradiction_queue SET status=?, resolution_note=?, updated_at=? WHERE contradiction_id=?",
            (status, resolution_note, now, contradiction_id),
        )
        if row and str(row["spawned_lead_id"] or ""):
            self.update_lead_status(str(row["spawned_lead_id"]), "corroborated", notes=resolution_note)
        self.conn.commit()

    def record_dead_end(
        self,
        case_id: str,
        dead_end_id: str,
        query_or_target: str,
        reason: str,
        strategy_used: str = "",
        hop_depth: int = 1,
    ) -> None:
        self.conn.execute(
            """INSERT OR IGNORE INTO dead_end_registry
               (dead_end_id, case_id, query_or_target, reason, strategy_used, hop_depth, recorded_at)
               VALUES(?,?,?,?,?,?,?)""",
            (dead_end_id, case_id, query_or_target, reason, strategy_used, int(hop_depth), _utc_now()),
        )
        self.conn.commit()

    def poll_watchlist_targets(self, case_id: str, force_due: bool = False) -> dict[str, Any]:
        """Check parked status=watching leads (local files or HTTPS URLs), detect SHA-256 diffs, and auto-reopen cases."""
        now_ep = _utc_epoch()
        if force_due:
            rows = self.conn.execute(
                "SELECT * FROM leads_frontier WHERE case_id=? AND status='watching'",
                (case_id,),
            ).fetchall()
        else:
            rows = self.conn.execute(
                "SELECT * FROM leads_frontier WHERE case_id=? AND status='watching' AND next_recheck_epoch <= ?",
                (case_id, now_ep),
            ).fetchall()

        checked = 0
        changed_leads: list[dict[str, Any]] = []
        iv = float(self.grid.get_int("inv_default_watch_interval_seconds"))
        reopen_prio = self.grid.get_float("inv_reopen_delta_priority")
        http_timeout = self.grid.get_int("http_timeout_seconds")

        for r in rows:
            checked += 1
            lid = str(r["lead_id"])
            ref = str(r["target_ref"] or "").strip()
            old_sha = str(r["watch_sha256"] or "")
            new_bytes: bytes | None = None
            if ref.startswith("https://"):
                try:
                    req = urllib.request.Request(ref, headers={"User-Agent": str(self.grid.get("user_agent"))})
                    with urllib.request.urlopen(req, timeout=http_timeout) as resp:
                        new_bytes = resp.read()
                except Exception:
                    new_bytes = None
            elif ref and Path(ref).is_file():
                new_bytes = Path(ref).read_bytes()

            if new_bytes is None:
                continue
            new_sha = hashlib.sha256(new_bytes).hexdigest()
            if old_sha and new_sha != old_sha:
                next_hop = int(r["hop_depth"] or 0) + 1
                delta_ev_id = f"ev_watch_delta_{lid}_{next_hop}"
                self.record_evidence(
                    case_id,
                    delta_ev_id,
                    ref,
                    f"Watched target changed (SHA-256 updated from {old_sha} to {new_sha}); case automatically reopened for delta verification.",
                    provenance_tag="recorded",
                    lead_id=lid,
                    raw_content=new_sha,
                )
                delta_lid = f"lead_delta_{lid}_{next_hop}"
                self.add_lead(
                    case_id,
                    delta_lid,
                    "watchlist_delta",
                    f"Analyze newly changed watched target: {ref}",
                    target_ref=ref,
                    parent_lead_id=lid,
                    hop_depth=next_hop,
                    priority=reopen_prio,
                    status="unexplored",
                )
                self.update_lead_status(lid, "watching", notes=f"Delta detected at hop {next_hop}", watch_sha256=new_sha, next_recheck_epoch=now_ep + iv)
                self.conn.execute("UPDATE cases SET status='investigating', updated_at=? WHERE case_id=?", (_utc_now(), case_id))
                self.conn.commit()
                changed_leads.append({"lead_id": lid, "target_ref": ref, "old_sha256": old_sha, "new_sha256": new_sha, "spawned_lead_id": delta_lid})
            else:
                self.update_lead_status(lid, "watching", notes="No hash change on recheck", watch_sha256=new_sha, next_recheck_epoch=now_ep + iv)

        return {"case_id": case_id, "watched_checked": checked, "changes_detected": len(changed_leads), "changed_leads": changed_leads}

    def export_closure_dossier(self, case_id: str, out_path: Path | None = None) -> dict[str, Any]:
        case_row = self.conn.execute("SELECT * FROM cases WHERE case_id=?", (case_id,)).fetchone()
        if not case_row:
            raise KeyError(f"Unknown case_id: {case_id}")
        case = dict(case_row)
        leads = [dict(r) for r in self.conn.execute("SELECT * FROM leads_frontier WHERE case_id=? ORDER BY priority DESC, hop_depth ASC", (case_id,)).fetchall()]
        hyps = [dict(r) for r in self.conn.execute("SELECT * FROM hypotheses_ledger WHERE case_id=? ORDER BY is_null_hypothesis ASC, support_score DESC", (case_id,)).fetchall()]
        evs = [dict(r) for r in self.conn.execute("SELECT * FROM evidence_items WHERE case_id=? ORDER BY captured_at ASC", (case_id,)).fetchall()]
        contras = [dict(r) for r in self.conn.execute("SELECT * FROM contradiction_queue WHERE case_id=? ORDER BY created_at ASC", (case_id,)).fetchall()]
        deads = [dict(r) for r in self.conn.execute("SELECT * FROM dead_end_registry WHERE case_id=? ORDER BY recorded_at DESC", (case_id,)).fetchall()]

        dossier = {
            "schema_id": "universal.investigation_closure_dossier.v1",
            "generated_at": _utc_now(),
            "provenance_tag": "recorded",
            "disclaimer": "All findings below represent documented investigative leads and verifiable primary evidence, not proof of wrongdoing or legal conclusions.",
            "case_id": case_id,
            "scope_id": case["scope_id"],
            "title": case["title"],
            "question": case["question"],
            "status": case["status"],
            "max_hop_depth": int(case["max_hop_depth"] or 0),
            "confidence_axes": {
                "search_relevance": int(case["search_relevance"] or 0),
                "source_confidence": int(case["source_confidence"] or 0),
                "claim_support": int(case["claim_support"] or 0),
                "permission_to_act": int(case["permission_to_act"] or 0),
            },
            "leads_frontier": leads,
            "hypotheses_ledger": hyps,
            "evidence_items": evs,
            "contradiction_queue": contras,
            "dead_end_registry": deads,
        }
        if out_path is not None:
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(json.dumps(dossier, indent=1) + "\n", encoding="utf-8")
        return dossier

    def compile_wakeup_packet(
        self,
        case_id: str,
        out_dir: Path,
        persistence_cfg: dict[str, Any] | None = None,
        stall_reason: str = "",
    ) -> dict[str, Any]:
        """Compile a stateless, fresh-context CASE_WAKEUP_PACKET.md so Hop 100 is as sharp as Hop 1."""
        out_dir.mkdir(parents=True, exist_ok=True)
        dossier = self.export_closure_dossier(case_id)
        top_n = self.grid.get_int("inv_wakeup_top_leads")
        max_deads = self.grid.get_int("inv_max_dead_ends_in_wakeup")
        open_leads = [l for l in dossier["leads_frontier"] if l["status"] in ("unexplored", "leased")][:top_n]
        watching_leads = [l for l in dossier["leads_frontier"] if l["status"] == "watching"][:top_n]
        open_contras = [c for c in dossier["contradiction_queue"] if c["status"] == "open"]
        ladder = dict((persistence_cfg or {}).get("escalation_ladder") or {})
        escalation = dict(ladder.get(stall_reason) or {}) if stall_reason else {}

        md_lines = [
            f"# Fresh-Context Case Wakeup Packet: {dossier['title']}",
            "",
            f"- Case ID: `{case_id}` (Scope: `{dossier['scope_id']}`)",
            f"- Status: `{dossier['status']}` | Max Hop Depth: `{dossier['max_hop_depth']}`",
            f"- Primary Question: {dossier['question']}",
            f"- 4-Axis Confidence (0-100): search `{dossier['confidence_axes']['search_relevance']}`, source `{dossier['confidence_axes']['source_confidence']}`, support `{dossier['confidence_axes']['claim_support']}`, action `{dossier['confidence_axes']['permission_to_act']}`",
            "",
            "## Next Priority Frontier Leads",
            "",
        ]
        if open_leads:
            for l in open_leads:
                md_lines.append(f"- `[hop {l['hop_depth']} | prio {l['priority']} | {l['lead_kind']}]` **{l['lead_id']}**: {l['summary']} (target: `{l['target_ref']}`)")
        else:
            md_lines.append("- None open right now.")

        md_lines.extend(["", "## Analysis of Competing Hypotheses (ACH Matrix)", "", "| Hypothesis | Null? | Support | Disconfirm | Falsification Attempts | Unknowns | Status |", "|---|---|---|---|---|---|---|"])
        for h in dossier["hypotheses_ledger"]:
            md_lines.append(
                f"| `{h['hypothesis_id']}`: {h['statement']} | `{bool(h['is_null_hypothesis'])}` | `{h['support_score']}` | `{h['disconfirm_score']}` | `{h['falsification_attempts']}` | `{h['open_unknowns']}` | `{h['status']}` |"
            )

        if open_contras:
            md_lines.extend(["", "## Open Contradictions Requiring Reconciliation", ""])
            for c in open_contras:
                md_lines.append(f"- **{c['contradiction_id']}** (`{c['evidence_a_id']}` vs `{c['evidence_b_id']}`): {c['description']}")

        if watching_leads:
            md_lines.extend(["", "## Parked Watchlist Monitors", ""])
            for wl in watching_leads:
                md_lines.append(f"- `{wl['lead_id']}` watching `{wl['target_ref']}` (sha256: `{wl['watch_sha256']}`)")

        if escalation:
            md_lines.extend(["", "## Active Stall-Recovery Escalation Rung", "", f"- Trigger: `{stall_reason}` -> Strategy: `{escalation.get('next_strategy')}`", f"- Action: {escalation.get('action')}"])

        if dossier["dead_end_registry"]:
            md_lines.extend(["", "## Dead-End Registry (Do Not Repeat)", ""])
            for d in dossier["dead_end_registry"][:max_deads]:
                md_lines.append(f"- `[hop {d['hop_depth']}]` `{d['query_or_target']}`: {d['reason']}")

        md_text = "\n".join(md_lines) + "\n"
        md_path = out_dir / "CASE_WAKEUP_PACKET.md"
        md_path.write_text(md_text, encoding="utf-8")
        json_path = out_dir / "case_wakeup_packet.json"
        packet_meta = {
            "schema_id": "universal.case_wakeup_packet.v1",
            "generated_at": _utc_now(),
            "case_id": case_id,
            "wakeup_md_path": str(md_path),
            "wakeup_sha256": hashlib.sha256(md_text.encode("utf-8")).hexdigest(),
            "open_leads_count": len(open_leads),
            "watching_leads_count": len(watching_leads),
            "open_contradictions_count": len(open_contras),
            "escalation": escalation,
        }
        json_path.write_text(json.dumps(packet_meta, indent=1) + "\n", encoding="utf-8")
        return packet_meta


def evaluate_case_transition(
    store: InvestigationStateStore,
    case_id: str,
    out_dir: Path,
    grid: NodeGrid,
) -> dict[str, Any]:
    """Export case dossier, run Probe #29 anti-premature-closure gate, and emit explicit next transition."""
    from .advanced_systems_probes import run_investigation_persistence_probe

    out_dir.mkdir(parents=True, exist_ok=True)
    dossier_path = out_dir / f"{case_id}_closure_dossier.json"
    dossier = store.export_closure_dossier(case_id, out_path=dossier_path)
    probe_res = run_investigation_persistence_probe(dossier_path, out_dir, grid)

    watching_n = sum(1 for l in dossier["leads_frontier"] if l["status"] == "watching")
    blocked_n = sum(1 for l in dossier["leads_frontier"] if l["status"] == "blocked_needs_records")
    open_n = sum(1 for l in dossier["leads_frontier"] if l["status"] in ("unexplored", "leased"))

    if probe_res["passed"]:
        decision = "VERIFIED_CLOSURE"
    elif open_n > 0:
        decision = "CONTINUE_NEXT_HOP"
    elif watching_n > 0:
        decision = "PARK_WATCHLIST"
    elif blocked_n > 0:
        decision = "ESCALATE_TO_OWNER"
    else:
        decision = "CONTINUE_NEXT_HOP"

    return {
        "case_id": case_id,
        "transition_decision": decision,
        "dossier_path": str(dossier_path),
        "probe_result": probe_res,
    }
