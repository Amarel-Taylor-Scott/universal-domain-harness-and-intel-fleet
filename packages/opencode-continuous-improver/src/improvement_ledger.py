"""Pure-stdlib SQLite WAL persistent ledger for continuous investigation & improvement campaigns."""
from __future__ import annotations

import datetime as dt
import json
import sqlite3
from pathlib import Path
from typing import Any

from .grid_kernel import NodeGrid


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS campaigns (
    campaign_id TEXT PRIMARY KEY,
    profile_id TEXT NOT NULL,
    workspace_dir TEXT NOT NULL,
    target_relpath TEXT NOT NULL,
    opencode_session_id TEXT DEFAULT '',
    status TEXT DEFAULT 'active',
    best_score REAL DEFAULT 0.0,
    passes_completed INTEGER DEFAULT 0,
    stalled_passes INTEGER DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS iterations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    campaign_id TEXT NOT NULL,
    pass_index INTEGER NOT NULL,
    track_id TEXT NOT NULL,
    executor TEXT NOT NULL,
    decision TEXT NOT NULL,
    score_before REAL NOT NULL,
    score_after REAL NOT NULL,
    composite_before REAL NOT NULL,
    composite_after REAL NOT NULL,
    probe_passed INTEGER NOT NULL,
    git_commit TEXT DEFAULT '',
    screenshot_path TEXT DEFAULT '',
    metrics_json TEXT DEFAULT '{}',
    diagnostics_json TEXT DEFAULT '[]',
    summary TEXT DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS lessons_learned (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    campaign_id TEXT NOT NULL,
    track_id TEXT NOT NULL,
    outcome TEXT NOT NULL,
    lesson_text TEXT NOT NULL,
    created_at TEXT NOT NULL
);
"""


def utc_now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


class ImprovementLedger:
    """Persistent WAL SQLite store tracking campaigns, monotonic decisions, git commits, and lessons."""

    def __init__(self, db_path: Path, grid: NodeGrid) -> None:
        self.db_path = db_path
        self.grid = grid
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        busy_ms = grid.get_int("sqlite_busy_timeout_ms")
        timeout_s = max(1.0, float(busy_ms) / float(grid.get_int("ms_per_second")))
        self.conn = sqlite3.connect(str(db_path), timeout=timeout_s)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute(f"PRAGMA busy_timeout={busy_ms}")
        self.conn.executescript(SCHEMA_SQL)
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    def ensure_campaign(
        self,
        campaign_id: str,
        profile_id: str,
        workspace_dir: str,
        target_relpath: str,
    ) -> dict[str, Any]:
        row = self.conn.execute("SELECT * FROM campaigns WHERE campaign_id=?", (campaign_id,)).fetchone()
        if row:
            return dict(row)
        now = utc_now_iso()
        self.conn.execute(
            """INSERT INTO campaigns
               (campaign_id, profile_id, workspace_dir, target_relpath, created_at, updated_at)
               VALUES(?,?,?,?,?,?)""",
            (campaign_id, profile_id, workspace_dir, target_relpath, now, now),
        )
        self.conn.commit()
        return dict(self.conn.execute("SELECT * FROM campaigns WHERE campaign_id=?", (campaign_id,)).fetchone())

    def update_campaign(
        self,
        campaign_id: str,
        *,
        opencode_session_id: str | None = None,
        status: str | None = None,
        best_score: float | None = None,
        passes_completed: int | None = None,
        stalled_passes: int | None = None,
    ) -> None:
        cur = self.conn.execute("SELECT * FROM campaigns WHERE campaign_id=?", (campaign_id,)).fetchone()
        if not cur:
            return
        self.conn.execute(
            """UPDATE campaigns SET
               opencode_session_id=?, status=?, best_score=?, passes_completed=?, stalled_passes=?, updated_at=?
               WHERE campaign_id=?""",
            (
                opencode_session_id if opencode_session_id is not None else cur["opencode_session_id"],
                status if status is not None else cur["status"],
                best_score if best_score is not None else cur["best_score"],
                passes_completed if passes_completed is not None else cur["passes_completed"],
                stalled_passes if stalled_passes is not None else cur["stalled_passes"],
                utc_now_iso(),
                campaign_id,
            ),
        )
        self.conn.commit()

    def record_iteration(
        self,
        campaign_id: str,
        pass_index: int,
        track_id: str,
        executor: str,
        decision: str,
        score_before: float,
        score_after: float,
        composite_before: float,
        composite_after: float,
        probe_passed: bool,
        git_commit: str,
        screenshot_path: str,
        metrics: dict[str, Any],
        diagnostics: list[str],
        summary: str,
    ) -> None:
        self.conn.execute(
            """INSERT INTO iterations
               (campaign_id, pass_index, track_id, executor, decision, score_before, score_after,
                composite_before, composite_after, probe_passed, git_commit, screenshot_path,
                metrics_json, diagnostics_json, summary, created_at)
               VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                campaign_id,
                pass_index,
                track_id,
                executor,
                decision,
                score_before,
                score_after,
                composite_before,
                composite_after,
                1 if probe_passed else 0,
                git_commit,
                screenshot_path,
                json.dumps(metrics),
                json.dumps(diagnostics),
                summary,
                utc_now_iso(),
            ),
        )
        self.conn.commit()

    def add_lesson(self, campaign_id: str, track_id: str, outcome: str, lesson_text: str) -> None:
        self.conn.execute(
            "INSERT INTO lessons_learned(campaign_id, track_id, outcome, lesson_text, created_at) VALUES(?,?,?,?,?)",
            (campaign_id, track_id, outcome, lesson_text, utc_now_iso()),
        )
        self.conn.commit()

    def recent_lessons(self, campaign_id: str) -> list[dict[str, Any]]:
        lim = self.grid.get_int("max_lessons_in_prompt")
        rows = self.conn.execute(
            "SELECT track_id, outcome, lesson_text, created_at FROM lessons_learned WHERE campaign_id=? ORDER BY id DESC LIMIT ?",
            (campaign_id, lim),
        ).fetchall()
        return [dict(r) for r in rows]

    def track_yield_stats(self, campaign_id: str) -> dict[str, dict[str, Any]]:
        """Aggregate per-track keep/revert counts and average composite gain for adaptive track selection."""
        rows = self.conn.execute(
            """SELECT track_id,
                      SUM(CASE WHEN decision = 'kept' THEN 1 ELSE 0 END) AS kept_count,
                      SUM(CASE WHEN decision = 'reverted' THEN 1 ELSE 0 END) AS reverted_count,
                      AVG(composite_after - composite_before) AS avg_delta
               FROM iterations
               WHERE campaign_id = ? AND decision IN ('kept', 'reverted')
               GROUP BY track_id""",
            (campaign_id,),
        ).fetchall()
        out: dict[str, dict[str, Any]] = {}
        for r in rows:
            out[str(r["track_id"])] = {
                "kept": int(r["kept_count"] or 0),
                "reverted": int(r["reverted_count"] or 0),
                "avg_delta": float(r["avg_delta"] or 0.0),
            }
        return out

    def campaign_report(self, campaign_id: str) -> dict[str, Any]:
        camp = self.conn.execute("SELECT * FROM campaigns WHERE campaign_id=?", (campaign_id,)).fetchone()
        iters = self.conn.execute(
            "SELECT * FROM iterations WHERE campaign_id=? ORDER BY pass_index ASC, id ASC",
            (campaign_id,),
        ).fetchall()
        lessons = self.recent_lessons(campaign_id)
        return {
            "campaign": dict(camp) if camp else None,
            "iterations": [dict(r) for r in iters],
            "track_yields": self.track_yield_stats(campaign_id),
            "recent_lessons": lessons,
        }
