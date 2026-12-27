"""Persistent SQLite WAL state ledger for multi-month spider operation.

Tracks every discovered URL, content SHA-256, local verification score, remote check score,
submission receipt, enrichment receipt, artifact attachment, robots.txt cache, host circuit
breaker state, demand seeds, refusal feedback patterns, and supersession history (nothing deleted).
"""
from __future__ import annotations

import datetime as dt
import json
import sqlite3
from pathlib import Path
from typing import Any

from .grid_config import NodeGrid


def utc_now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def utc_epoch() -> float:
    return dt.datetime.now(dt.timezone.utc).timestamp()


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS discovered_sources (
    url TEXT PRIMARY KEY,
    lane_id TEXT NOT NULL,
    host TEXT NOT NULL,
    content_sha256 TEXT DEFAULT '',
    extracted_sha256 TEXT DEFAULT '',
    last_http_status INTEGER DEFAULT 0,
    last_fetched_at TEXT DEFAULT '',
    next_check_at REAL DEFAULT 0.0,
    latest_bit_id TEXT DEFAULT '',
    latest_remote_state TEXT DEFAULT '',
    times_changed INTEGER DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_sources_next_check ON discovered_sources(lane_id, next_check_at);
CREATE INDEX IF NOT EXISTS idx_sources_host ON discovered_sources(host);

CREATE TABLE IF NOT EXISTS submission_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lane_id TEXT NOT NULL,
    action_kind TEXT NOT NULL,
    url TEXT NOT NULL,
    host TEXT NOT NULL,
    title TEXT NOT NULL,
    content_sha256 TEXT NOT NULL,
    local_title_share REAL DEFAULT 0.0,
    local_word_share REAL DEFAULT 0.0,
    local_number_share REAL DEFAULT 0.0,
    local_level INTEGER DEFAULT 0,
    remote_check_score INTEGER DEFAULT 0,
    remote_check_ok INTEGER DEFAULT 0,
    submitted INTEGER DEFAULT 0,
    remote_bit_id TEXT DEFAULT '',
    remote_state TEXT DEFAULT '',
    refusal_reason TEXT DEFAULT '',
    supersedes_url TEXT DEFAULT '',
    payload_json TEXT NOT NULL,
    response_json TEXT DEFAULT '',
    created_at TEXT NOT NULL,
    synced_at TEXT DEFAULT ''
);
CREATE INDEX IF NOT EXISTS idx_sub_url ON submission_history(url);
CREATE INDEX IF NOT EXISTS idx_sub_state ON submission_history(remote_state);
CREATE INDEX IF NOT EXISTS idx_sub_lane ON submission_history(lane_id, created_at);

CREATE TABLE IF NOT EXISTS enrichment_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lane_id TEXT NOT NULL,
    target_bit_id TEXT NOT NULL,
    enrichment_sha256 TEXT NOT NULL,
    submitted INTEGER DEFAULT 0,
    remote_state TEXT DEFAULT '',
    payload_json TEXT NOT NULL,
    response_json TEXT DEFAULT '',
    created_at TEXT NOT NULL
);
CREATE UNIQUE INDEX IF NOT EXISTS idx_enrich_dedupe ON enrichment_history(target_bit_id, enrichment_sha256);

CREATE TABLE IF NOT EXISTS artifact_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lane_id TEXT NOT NULL,
    target_bit_id TEXT NOT NULL,
    artifact_sha256 TEXT NOT NULL,
    artifact_name TEXT NOT NULL,
    byte_size INTEGER DEFAULT 0,
    submitted INTEGER DEFAULT 0,
    response_json TEXT DEFAULT '',
    created_at TEXT NOT NULL
);
CREATE UNIQUE INDEX IF NOT EXISTS idx_artifact_dedupe ON artifact_history(target_bit_id, artifact_sha256);

CREATE TABLE IF NOT EXISTS robots_cache (
    host TEXT PRIMARY KEY,
    robots_text TEXT NOT NULL,
    fetched_epoch REAL NOT NULL,
    http_status INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS host_health (
    host TEXT PRIMARY KEY,
    last_request_epoch REAL DEFAULT 0.0,
    cooldown_until_epoch REAL DEFAULT 0.0,
    consecutive_errors INTEGER DEFAULT 0,
    last_status INTEGER DEFAULT 0,
    last_error TEXT DEFAULT '',
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS demand_seeds (
    seed_key TEXT PRIMARY KEY,
    source_kind TEXT NOT NULL,
    topic_text TEXT NOT NULL,
    priority_score REAL DEFAULT 0.0,
    asked_count INTEGER DEFAULT 0,
    existing_bits INTEGER DEFAULT 0,
    status TEXT DEFAULT 'open',
    discovered_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS run_receipts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lane_id TEXT NOT NULL,
    started_at TEXT NOT NULL,
    finished_at TEXT NOT NULL,
    scanned INTEGER DEFAULT 0,
    changed INTEGER DEFAULT 0,
    local_passed INTEGER DEFAULT 0,
    remote_checked INTEGER DEFAULT 0,
    submitted INTEGER DEFAULT 0,
    enriched INTEGER DEFAULT 0,
    artifacts_attached INTEGER DEFAULT 0,
    skipped_unchanged INTEGER DEFAULT 0,
    blocked_or_refused INTEGER DEFAULT 0,
    notes TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS refusal_feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    reason TEXT NOT NULL,
    observed_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS grid_ledger_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    schema_id TEXT NOT NULL,
    generation INTEGER NOT NULL,
    lifecycle_state TEXT NOT NULL,
    detail_json TEXT NOT NULL,
    created_at TEXT NOT NULL
);
"""


class StateLedger:
    """Append-preserving SQLite WAL ledger shared safely across concurrent systemd timers."""

    def __init__(self, db_path: Path, grid: NodeGrid) -> None:
        self.db_path = db_path
        self.grid = grid
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        timeout_ms = grid.get_int("sqlite_busy_timeout_ms")
        ms_div = int(grid.get("time_unit_seconds")["ms_per_second"])
        timeout_sec = max(1.0, float(timeout_ms) / float(ms_div))
        self.conn = sqlite3.connect(str(self.db_path), timeout=timeout_sec)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute(f"PRAGMA busy_timeout={timeout_ms}")
        self.conn.execute("PRAGMA synchronous=NORMAL")
        self.conn.executescript(SCHEMA_SQL)
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    def record_grid_event(self, lifecycle_state: str, detail: dict[str, Any]) -> None:
        self.conn.execute(
            "INSERT INTO grid_ledger_events(schema_id, generation, lifecycle_state, detail_json, created_at) VALUES(?,?,?,?,?)",
            (self.grid.schema_id, self.grid.generation, lifecycle_state, json.dumps(detail), utc_now_iso()),
        )
        self.conn.commit()

    def get_source(self, url: str) -> dict[str, Any] | None:
        row = self.conn.execute("SELECT * FROM discovered_sources WHERE url = ?", (url,)).fetchone()
        return dict(row) if row else None

    def upsert_source(
        self,
        url: str,
        lane_id: str,
        host: str,
        content_sha256: str,
        extracted_sha256: str,
        http_status: int,
        next_check_at: float,
        latest_bit_id: str = "",
        latest_remote_state: str = "",
        changed: bool = False,
    ) -> None:
        now = utc_now_iso()
        existing = self.get_source(url)
        if existing is None:
            self.conn.execute(
                """INSERT INTO discovered_sources
                (url, lane_id, host, content_sha256, extracted_sha256, last_http_status, last_fetched_at,
                 next_check_at, latest_bit_id, latest_remote_state, times_changed, created_at, updated_at)
                VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    url, lane_id, host, content_sha256, extracted_sha256, http_status, now,
                    next_check_at, latest_bit_id, latest_remote_state, 1 if changed else 0, now, now,
                ),
            )
        else:
            times = int(existing["times_changed"]) + (1 if changed else 0)
            bit_id = latest_bit_id or str(existing["latest_bit_id"])
            rem_state = latest_remote_state or str(existing["latest_remote_state"])
            self.conn.execute(
                """UPDATE discovered_sources SET
                   lane_id=?, host=?, content_sha256=?, extracted_sha256=?, last_http_status=?,
                   last_fetched_at=?, next_check_at=?, latest_bit_id=?, latest_remote_state=?,
                   times_changed=?, updated_at=?
                   WHERE url=?""",
                (
                    lane_id, host, content_sha256, extracted_sha256, http_status,
                    now, next_check_at, bit_id, rem_state, times, now, url,
                ),
            )
        self.conn.commit()

    def due_sources_for_audit(self, now_epoch: float, limit: int) -> list[dict[str, Any]]:
        rows = self.conn.execute(
            """SELECT * FROM discovered_sources
               WHERE next_check_at > 0 AND next_check_at <= ?
               ORDER BY next_check_at ASC LIMIT ?""",
            (now_epoch, limit),
        ).fetchall()
        return [dict(r) for r in rows]

    def has_submitted_content_hash(self, url: str, extracted_sha256: str) -> bool:
        row = self.conn.execute(
            """SELECT 1 FROM submission_history
               WHERE url = ? AND content_sha256 = ? AND submitted = 1 LIMIT 1""",
            (url, extracted_sha256),
        ).fetchone()
        return row is not None

    def record_submission(
        self,
        lane_id: str,
        action_kind: str,
        url: str,
        host: str,
        title: str,
        content_sha256: str,
        local_metrics: dict[str, Any],
        remote_check_score: int,
        remote_check_ok: bool,
        submitted: bool,
        remote_bit_id: str,
        remote_state: str,
        refusal_reason: str,
        payload: dict[str, Any],
        response: dict[str, Any],
        supersedes_url: str = "",
    ) -> None:
        self.conn.execute(
            """INSERT INTO submission_history
            (lane_id, action_kind, url, host, title, content_sha256,
             local_title_share, local_word_share, local_number_share, local_level,
             remote_check_score, remote_check_ok, submitted, remote_bit_id, remote_state,
             refusal_reason, supersedes_url, payload_json, response_json, created_at)
            VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                lane_id, action_kind, url, host, title, content_sha256,
                float(local_metrics.get("title", 0.0)),
                float(local_metrics.get("share", 0.0)),
                float(local_metrics.get("numbers", 1.0) if local_metrics.get("numbers") is not None else 1.0),
                int(local_metrics.get("level", 0)),
                int(remote_check_score),
                1 if remote_check_ok else 0,
                1 if submitted else 0,
                remote_bit_id,
                remote_state,
                refusal_reason,
                supersedes_url,
                json.dumps(payload),
                json.dumps(response),
                utc_now_iso(),
            ),
        )
        self.conn.commit()

    def has_enrichment(self, target_bit_id: str, enrichment_sha256: str) -> bool:
        row = self.conn.execute(
            "SELECT 1 FROM enrichment_history WHERE target_bit_id=? AND enrichment_sha256=? LIMIT 1",
            (target_bit_id, enrichment_sha256),
        ).fetchone()
        return row is not None

    def record_enrichment(
        self,
        lane_id: str,
        target_bit_id: str,
        enrichment_sha256: str,
        submitted: bool,
        remote_state: str,
        payload: dict[str, Any],
        response: dict[str, Any],
    ) -> None:
        self.conn.execute(
            """INSERT OR IGNORE INTO enrichment_history
            (lane_id, target_bit_id, enrichment_sha256, submitted, remote_state, payload_json, response_json, created_at)
            VALUES(?,?,?,?,?,?,?,?)""",
            (
                lane_id, target_bit_id, enrichment_sha256, 1 if submitted else 0,
                remote_state, json.dumps(payload), json.dumps(response), utc_now_iso(),
            ),
        )
        self.conn.commit()

    def has_artifact(self, target_bit_id: str, artifact_sha256: str) -> bool:
        row = self.conn.execute(
            "SELECT 1 FROM artifact_history WHERE target_bit_id=? AND artifact_sha256=? LIMIT 1",
            (target_bit_id, artifact_sha256),
        ).fetchone()
        return row is not None

    def record_artifact(
        self,
        lane_id: str,
        target_bit_id: str,
        artifact_sha256: str,
        artifact_name: str,
        byte_size: int,
        submitted: bool,
        response: dict[str, Any],
    ) -> None:
        self.conn.execute(
            """INSERT OR IGNORE INTO artifact_history
            (lane_id, target_bit_id, artifact_sha256, artifact_name, byte_size, submitted, response_json, created_at)
            VALUES(?,?,?,?,?,?,?,?)""",
            (
                lane_id, target_bit_id, artifact_sha256, artifact_name, int(byte_size),
                1 if submitted else 0, json.dumps(response), utc_now_iso(),
            ),
        )
        self.conn.commit()

    def get_robots(self, host: str) -> dict[str, Any] | None:
        row = self.conn.execute("SELECT * FROM robots_cache WHERE host=?", (host,)).fetchone()
        return dict(row) if row else None

    def save_robots(self, host: str, robots_text: str, http_status: int) -> None:
        self.conn.execute(
            """INSERT INTO robots_cache(host, robots_text, fetched_epoch, http_status)
               VALUES(?,?,?,?)
               ON CONFLICT(host) DO UPDATE SET robots_text=excluded.robots_text,
               fetched_epoch=excluded.fetched_epoch, http_status=excluded.http_status""",
            (host, robots_text, utc_epoch(), int(http_status)),
        )
        self.conn.commit()

    def get_host_health(self, host: str) -> dict[str, Any] | None:
        row = self.conn.execute("SELECT * FROM host_health WHERE host=?", (host,)).fetchone()
        return dict(row) if row else None

    def update_host_health(
        self,
        host: str,
        last_status: int,
        cooldown_until_epoch: float = 0.0,
        error_msg: str = "",
        reset_errors: bool = False,
    ) -> None:
        existing = self.get_host_health(host)
        errs = 0 if reset_errors else (int(existing["consecutive_errors"]) + 1 if existing else 1)
        cd = max(cooldown_until_epoch, float(existing["cooldown_until_epoch"])) if (existing and not reset_errors) else cooldown_until_epoch
        now = utc_now_iso()
        self.conn.execute(
            """INSERT INTO host_health
               (host, last_request_epoch, cooldown_until_epoch, consecutive_errors, last_status, last_error, updated_at)
               VALUES(?,?,?,?,?,?,?)
               ON CONFLICT(host) DO UPDATE SET
               last_request_epoch=excluded.last_request_epoch,
               cooldown_until_epoch=excluded.cooldown_until_epoch,
               consecutive_errors=excluded.consecutive_errors,
               last_status=excluded.last_status,
               last_error=excluded.last_error,
               updated_at=excluded.updated_at""",
            (host, utc_epoch(), cd, errs, int(last_status), error_msg, now),
        )
        self.conn.commit()

    def upsert_demand_seed(
        self,
        seed_key: str,
        source_kind: str,
        topic_text: str,
        priority_score: float,
        asked_count: int,
        existing_bits: int,
    ) -> None:
        now = utc_now_iso()
        self.conn.execute(
            """INSERT INTO demand_seeds
               (seed_key, source_kind, topic_text, priority_score, asked_count, existing_bits, status, discovered_at, updated_at)
               VALUES(?,?,?,?,?,?,'open',?,?)
               ON CONFLICT(seed_key) DO UPDATE SET
               topic_text=excluded.topic_text, priority_score=excluded.priority_score,
               asked_count=excluded.asked_count, existing_bits=excluded.existing_bits,
               updated_at=excluded.updated_at""",
            (seed_key, source_kind, topic_text, float(priority_score), int(asked_count), int(existing_bits), now, now),
        )
        self.conn.commit()

    def top_demand_seeds(self, limit: int) -> list[dict[str, Any]]:
        rows = self.conn.execute(
            "SELECT * FROM demand_seeds WHERE status='open' ORDER BY priority_score DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]

    def sync_remote_states(self, remote_bits: list[dict[str, Any]]) -> dict[str, int]:
        counts = {"synced": 0, "shown": 0, "waiting": 0, "refused": 0}
        now = utc_now_iso()
        for item in remote_bits:
            title = str(item.get("title") or "").strip()
            state = str(item.get("state") or "").strip()
            reason = str(item.get("reason") or item.get("why") or "").strip()
            if not title or not state:
                continue
            cur = self.conn.execute(
                """UPDATE submission_history SET remote_state=?, refusal_reason=?, synced_at=?
                   WHERE title=? AND submitted=1""",
                (state, reason, now, title),
            )
            if cur.rowcount > 0:
                counts["synced"] += cur.rowcount
            if state in counts:
                counts[state] += 1
            if state == "refused" and reason:
                self.conn.execute(
                    "INSERT INTO refusal_feedback(title, reason, observed_at) VALUES(?,?,?)",
                    (title, reason, now),
                )
        self.conn.commit()
        return counts

    def record_run(self, lane_id: str, started_at: str, stats: dict[str, Any]) -> None:
        self.conn.execute(
            """INSERT INTO run_receipts
            (lane_id, started_at, finished_at, scanned, changed, local_passed, remote_checked,
             submitted, enriched, artifacts_attached, skipped_unchanged, blocked_or_refused, notes)
            VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                lane_id,
                started_at,
                utc_now_iso(),
                int(stats.get("scanned", 0)),
                int(stats.get("changed", 0)),
                int(stats.get("local_passed", 0)),
                int(stats.get("remote_checked", 0)),
                int(stats.get("submitted", 0)),
                int(stats.get("enriched", 0)),
                int(stats.get("artifacts_attached", 0)),
                int(stats.get("skipped_unchanged", 0)),
                int(stats.get("blocked_or_refused", 0)),
                str(stats.get("notes", "")),
            ),
        )
        self.conn.commit()

    def summary_stats(self) -> dict[str, Any]:
        def scalar(sql: str) -> int:
            r = self.conn.execute(sql).fetchone()
            return int(r[0]) if r and r[0] is not None else 0

        lanes = [
            dict(r)
            for r in self.conn.execute(
                """SELECT lane_id, COUNT(*) AS runs, SUM(scanned) AS scanned, SUM(submitted) AS submitted,
                          SUM(enriched) AS enriched, SUM(artifacts_attached) AS artifacts,
                          SUM(blocked_or_refused) AS refused, MAX(finished_at) AS last_run
                   FROM run_receipts GROUP BY lane_id ORDER BY lane_id"""
            ).fetchall()
        ]
        states = {
            str(r["remote_state"] or "unknown"): int(r["c"])
            for r in self.conn.execute(
                "SELECT remote_state, COUNT(*) AS c FROM submission_history WHERE submitted=1 GROUP BY remote_state"
            ).fetchall()
        }
        return {
            "tracked_sources": scalar("SELECT COUNT(*) FROM discovered_sources"),
            "total_submissions": scalar("SELECT COUNT(*) FROM submission_history WHERE submitted=1"),
            "total_enrichments": scalar("SELECT COUNT(*) FROM enrichment_history WHERE submitted=1"),
            "total_artifacts": scalar("SELECT COUNT(*) FROM artifact_history WHERE submitted=1"),
            "total_demand_seeds": scalar("SELECT COUNT(*) FROM demand_seeds"),
            "total_runs": scalar("SELECT COUNT(*) FROM run_receipts"),
            "submission_states": states,
            "lanes": lanes,
        }
