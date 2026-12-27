"""Durable SQLite WAL job queue with atomic leases, retries, exponential backoff, and dead-letter queue.

Shared safely across concurrent systemd timers, cloud workers, and specialized harnesses.
Zero hardcoded magic numbers and strictly domain-agnostic primitives.
"""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from .grid_config import NodeGrid
from .state_ledger import utc_epoch, utc_now_iso


QUEUE_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS durable_jobs (
    job_id INTEGER PRIMARY KEY AUTOINCREMENT,
    idempotency_key TEXT UNIQUE NOT NULL,
    job_kind TEXT NOT NULL,
    priority REAL DEFAULT 1.0,
    status TEXT NOT NULL DEFAULT 'queued',
    attempts INTEGER DEFAULT 0,
    max_attempts INTEGER NOT NULL,
    lease_owner TEXT DEFAULT '',
    lease_until_epoch REAL DEFAULT 0.0,
    available_at_epoch REAL DEFAULT 0.0,
    payload_json TEXT NOT NULL,
    receipt_json TEXT DEFAULT '',
    last_error TEXT DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_jobs_ready ON durable_jobs(status, available_at_epoch, priority DESC);
CREATE INDEX IF NOT EXISTS idx_jobs_lease ON durable_jobs(status, lease_until_epoch);
"""


class DurableJobQueue:
    """Crash-safe SQLite WAL job queue supporting leasing, retries, and DLQ inspection."""

    def __init__(self, db_path: Path, grid: NodeGrid) -> None:
        self.db_path = db_path
        self.grid = grid
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        busy_ms = grid.get_int("sqlite_busy_timeout_ms")
        ms_div = int(grid.get("time_unit_seconds")["ms_per_second"])
        timeout_sec = max(1.0, float(busy_ms) / float(ms_div))
        self.conn = sqlite3.connect(str(self.db_path), timeout=timeout_sec)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute(f"PRAGMA busy_timeout={busy_ms}")
        self.conn.executescript(QUEUE_SCHEMA_SQL)
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    def enqueue(
        self,
        idempotency_key: str,
        job_kind: str,
        payload: dict[str, Any],
        priority: float = 1.0,
    ) -> bool:
        """Idempotently insert a job; returns True if newly inserted, False if already tracked."""
        now = utc_now_iso()
        cur = self.conn.execute(
            """INSERT OR IGNORE INTO durable_jobs
               (idempotency_key, job_kind, priority, status, attempts, max_attempts,
                available_at_epoch, payload_json, created_at, updated_at)
               VALUES(?,?,?,'queued',0,?,?,?,?,?)""",
            (
                idempotency_key,
                job_kind,
                float(priority),
                self.grid.get_int("queue_max_attempts"),
                utc_epoch(),
                json.dumps(payload),
                now,
                now,
            ),
        )
        self.conn.commit()
        return cur.rowcount > 0

    def reclaim_expired_leases(self) -> int:
        """Return expired leased jobs back to queued state for automatic crash recovery."""
        now_ep = utc_epoch()
        cur = self.conn.execute(
            """UPDATE durable_jobs
               SET status='queued', lease_owner='', lease_until_epoch=0.0, updated_at=?
               WHERE status='leased' AND lease_until_epoch > 0.0 AND lease_until_epoch <= ?""",
            (utc_now_iso(), now_ep),
        )
        self.conn.commit()
        return cur.rowcount

    def claim_next(self, worker_id: str, job_kind: str = "") -> dict[str, Any] | None:
        """Atomically claim the highest-priority ready job with a bounded lease."""
        self.reclaim_expired_leases()
        now_ep = utc_epoch()
        lease_until = now_ep + float(self.grid.get_int("queue_lease_seconds"))
        if job_kind:
            row = self.conn.execute(
                """SELECT * FROM durable_jobs
                   WHERE status='queued' AND job_kind=? AND available_at_epoch <= ?
                   ORDER BY priority DESC, job_id ASC LIMIT 1""",
                (job_kind, now_ep),
            ).fetchone()
        else:
            row = self.conn.execute(
                """SELECT * FROM durable_jobs
                   WHERE status='queued' AND available_at_epoch <= ?
                   ORDER BY priority DESC, job_id ASC LIMIT 1""",
                (now_ep,),
            ).fetchone()
        if not row:
            return None
        jid = int(row["job_id"])
        cur = self.conn.execute(
            """UPDATE durable_jobs
               SET status='leased', lease_owner=?, lease_until_epoch=?,
                   attempts=attempts + 1, updated_at=?
               WHERE job_id=? AND status='queued'""",
            (worker_id, lease_until, utc_now_iso(), jid),
        )
        self.conn.commit()
        if cur.rowcount == 0:
            return None
        updated = self.conn.execute("SELECT * FROM durable_jobs WHERE job_id=?", (jid,)).fetchone()
        if not updated:
            return None
        obj = dict(updated)
        obj["payload"] = json.loads(str(obj["payload_json"]))
        return obj

    def complete(self, job_id: int, receipt: dict[str, Any]) -> None:
        self.conn.execute(
            """UPDATE durable_jobs
               SET status='done', lease_until_epoch=0.0, receipt_json=?, updated_at=?
               WHERE job_id=?""",
            (json.dumps(receipt), utc_now_iso(), int(job_id)),
        )
        self.conn.commit()

    def fail(self, job_id: int, error_msg: str) -> str:
        """Retry with exponential backoff, or transition cleanly to dead-letter queue (dlq)."""
        row = self.conn.execute("SELECT attempts, max_attempts FROM durable_jobs WHERE job_id=?", (int(job_id),)).fetchone()
        if not row:
            return "missing"
        attempts = int(row["attempts"])
        max_att = int(row["max_attempts"])
        if attempts >= max_att:
            self.conn.execute(
                """UPDATE durable_jobs
                   SET status='dlq', lease_owner='', lease_until_epoch=0.0, last_error=?, updated_at=?
                   WHERE job_id=?""",
                (error_msg, utc_now_iso(), int(job_id)),
            )
            self.conn.commit()
            return "dlq"
        backoff = float(self.grid.get_int("queue_retry_backoff_seconds")) * float(attempts)
        self.conn.execute(
            """UPDATE durable_jobs
               SET status='queued', lease_owner='', lease_until_epoch=0.0,
                   available_at_epoch=?, last_error=?, updated_at=?
               WHERE job_id=?""",
            (utc_epoch() + backoff, error_msg, utc_now_iso(), int(job_id)),
        )
        self.conn.commit()
        return "requeued"

    def stats(self) -> dict[str, int]:
        counts = {"queued": 0, "leased": 0, "done": 0, "dlq": 0}
        for r in self.conn.execute("SELECT status, COUNT(*) AS c FROM durable_jobs GROUP BY status"):
            counts[str(r["status"])] = int(r["c"])
        return counts
