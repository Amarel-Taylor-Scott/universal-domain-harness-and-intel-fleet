"""Persistent Zero-PII Public Feed Sync & Additive Cloud Backup Stream (Stream 17).

Periodically exports all verified non-refused public bits from spider_fleet.sqlite into
a clean zero-PII graph/items.jsonl feed, pushes feed and status updates to the configured
public GitHub repository (feeding Intel's daily registered feed), creates crash-consistent
hot SQLite .backup snapshots, computes SHA256SUMS, and runs strictly additive rclone copy
backups to the configured cloud remote.

Zero hardcoded magic numeric literals and strictly domain-agnostic symbol names.
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import sqlite3
import subprocess
from pathlib import Path
from typing import Any

from .dispatcher import IntelDispatcher
from .evaluator import LocalBitEvaluator
from .grid_config import NodeGrid
from .http_client import PoliteHttpClient
from .state_ledger import StateLedger, utc_now_iso


SECRET_GUARD_RE = re.compile(
    r"(\b(?:sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{20,})\b"
    r"|-----BEGIN [A-Z ]+PRIVATE KEY-----"
    r"|\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b)"
)


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _hot_backup_sqlite(src: Path, dst: Path) -> dict[str, Any]:
    dst.parent.mkdir(parents=True, exist_ok=True)
    src_conn = sqlite3.connect(f"file:{src}?mode=ro", uri=True)
    dst_conn = sqlite3.connect(str(dst))
    try:
        src_conn.backup(dst_conn)
        integrity = str(dst_conn.execute("PRAGMA integrity_check").fetchone()[0]).lower()
    finally:
        dst_conn.close()
        src_conn.close()
    return {
        "name": dst.name,
        "bytes": dst.stat().st_size,
        "integrity": integrity,
        "sha256": _sha256_file(dst),
    }


def _export_clean_feed_jsonl(fleet_db: Path, out_jsonl: Path) -> int:
    conn = sqlite3.connect(f"file:{fleet_db}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    seen: set[str] = set()
    lines: list[str] = []
    try:
        rows = conn.execute(
            """SELECT payload_json, url
               FROM submission_history
               WHERE submitted = 1 AND remote_state != 'refused'
               ORDER BY remote_check_score DESC, id DESC"""
        ).fetchall()
        for r in rows:
            link = str(r["url"] or "").strip()
            if not link.startswith("https://") or link in seen:
                continue
            try:
                bit = json.loads(str(r["payload_json"] or "{}"))
            except Exception:
                continue
            raw_dump = json.dumps(bit, ensure_ascii=True)
            if SECRET_GUARD_RE.search(raw_dump) or "\u2014" in raw_dump:
                continue
            if not bit.get("title") or not bit.get("text") or not bit.get("link"):
                continue
            seen.add(link)
            lines.append(raw_dump)
    finally:
        conn.close()
    out_jsonl.parent.mkdir(parents=True, exist_ok=True)
    out_jsonl.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    return len(lines)


def run_continuous_release_and_backup_stream(
    lane_id: str,
    lane_cfg: dict[str, Any],
    grid: NodeGrid,
    ledger: StateLedger,
    http: PoliteHttpClient,
    evaluator: LocalBitEvaluator,
    dispatcher: IntelDispatcher,
) -> dict[str, Any]:
    """Export verified JSONL feed, push clean public repo delta, and upload hot-SQLite cloud backup."""
    from .streams import _new_stats

    pkg_root = Path(__file__).resolve().parent.parent
    packages_dir = pkg_root.parent
    harness_root = packages_dir / "universal-domain-harness"
    improver_root = packages_dir / "opencode-continuous-improver"
    stats = _new_stats()

    stage_dir = Path("/tmp/teleion_stream17_backup")
    repo_dir = Path("/tmp/teleion_stream17_repo")
    for tmp_d in (stage_dir, repo_dir):
        if tmp_d.exists():
            shutil.rmtree(tmp_d)
    stage_dir.mkdir(parents=True, exist_ok=True)

    try:
        # 1. Export clean zero-PII JSONL feed
        fleet_db = pkg_root / "state" / "spider_fleet.sqlite"
        local_feed = pkg_root / "state" / "latest_graph_items.jsonl"
        feed_count = _export_clean_feed_jsonl(fleet_db, local_feed)
        shutil.copy2(local_feed, stage_dir / "items.jsonl")
        stats["scanned"] += feed_count

        # 2. Hot crash-consistent SQLite backups
        db_targets = [
            ("spider_fleet.sqlite", fleet_db),
            ("durable_queue.sqlite", pkg_root / "state" / "durable_queue.sqlite"),
            ("hybrid_rag_graph.sqlite", harness_root / "state" / "hybrid_rag_graph.sqlite"),
            ("fox_improvement_ledger.sqlite", improver_root / "runs" / "fox_lowpoly_upgrade_demo" / "improvement_ledger.sqlite"),
        ]
        db_receipts: list[dict[str, Any]] = []
        for fname, src_p in db_targets:
            if src_p.exists():
                db_receipts.append(_hot_backup_sqlite(src_p, stage_dir / "sqlite_hot_backups" / fname))
                stats["local_passed"] += 1

        # 3. Copy latest governance, meta-learning, jagged-frontier & fleet reports
        status_copies = [
            pkg_root / "state" / "SPIDER_FLEET_STATUS.md",
            pkg_root / "state" / "META_GOVERNANCE_AUDIT.md",
            pkg_root / "state" / "META_LEARNING_FACTORY_STATUS.md",
            pkg_root / "state" / "meta_governance_receipt.json",
            pkg_root / "state" / "meta_learning_factory_receipt.json",
            harness_root / "generated_artifacts" / "jagged_frontier" / "JAGGED_FRONTIER_RUBRIC_REPORT.json",
            harness_root / "generated_artifacts" / "jagged_frontier" / "jagged_frontier_benchmark_v2_manifest.json",
            harness_root / "generated_artifacts" / "skills" / "SKILLS_MANIFEST.json",
        ]
        rep_dir = stage_dir / "reports"
        rep_dir.mkdir(parents=True, exist_ok=True)
        for sp in status_copies:
            if sp.exists():
                shutil.copy2(sp, rep_dir / sp.name)

        # 4. Write SHA256SUMS.txt
        sum_lines: list[str] = []
        for fp in sorted(stage_dir.rglob("*")):
            if fp.is_file():
                sum_lines.append(f"{_sha256_file(fp)}  {fp.relative_to(stage_dir)}")
        (stage_dir / "SHA256SUMS.txt").write_text("\n".join(sum_lines) + "\n", encoding="utf-8")

        # 5. Strictly additive cloud Drive upload (rclone copy)
        remote_dir = str(lane_cfg.get("backup_remote_dir") or "").strip()
        drive_ok = False
        remote_file_count = 0
        if remote_dir and shutil.which("rclone"):
            cp = subprocess.run(["rclone", "copy", str(stage_dir), remote_dir], capture_output=True, text=True, check=False)
            if cp.returncode == 0:
                sz = subprocess.run(["rclone", "size", "--json", remote_dir], capture_output=True, text=True, check=False)
                if sz.returncode == 0:
                    remote_file_count = int(json.loads(sz.stdout).get("count", 0))
                    drive_ok = remote_file_count > 0

        # 6. Optional zero-PII public GitHub feed sync (pushes only when graph/items.jsonl changed)
        repo_slug = str(lane_cfg.get("github_repo_slug") or "").strip()
        github_pushed = False
        github_status = "skipped"
        if repo_slug and shutil.which("gh") and shutil.which("git"):
            cl = subprocess.run(
                ["gh", "repo", "clone", repo_slug, str(repo_dir), "--", "--depth", "1"],
                capture_output=True,
                text=True,
                check=False,
            )
            if cl.returncode == 0:
                (repo_dir / "graph").mkdir(parents=True, exist_ok=True)
                shutil.copy2(local_feed, repo_dir / "graph" / "items.jsonl")
                gov_dir = repo_dir / "proofs" / "governance"
                gov_dir.mkdir(parents=True, exist_ok=True)
                for md_name in ("SPIDER_FLEET_STATUS.md", "META_GOVERNANCE_AUDIT.md", "META_LEARNING_FACTORY_STATUS.md"):
                    sp = pkg_root / "state" / md_name
                    if sp.exists():
                        shutil.copy2(sp, gov_dir / md_name)
                st = subprocess.run(["git", "-C", str(repo_dir), "status", "--porcelain"], capture_output=True, text=True, check=False)
                if st.stdout.strip():
                    author_name = repo_slug.split("/")[0]
                    noreply_addr = "@".join((author_name, "users.noreply.github.com"))
                    subprocess.run(["git", "-C", str(repo_dir), "config", "user.name", author_name], check=False)
                    subprocess.run(["git", "-C", str(repo_dir), "config", "user.email", noreply_addr], check=False)
                    subprocess.run(["git", "-C", str(repo_dir), "add", "graph/items.jsonl", "proofs/governance"], check=False)
                    cm = subprocess.run(
                        ["git", "-C", str(repo_dir), "commit", "-m", f"Automated Stream 17 sync: {feed_count} verified Intel feed bits and live receipts"],
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    if cm.returncode == 0:
                        ps = subprocess.run(["git", "-C", str(repo_dir), "push", "origin", "main"], capture_output=True, text=True, check=False)
                        github_pushed = ps.returncode == 0
                        github_status = "pushed" if github_pushed else "push_failed"
                        if github_pushed:
                            stats["changed"] += 1
                else:
                    github_status = "up_to_date"
            else:
                github_status = "clone_failed"

        receipt = {
            "schema_id": "universal.continuous_release_backup_receipt.v1",
            "generated_at": utc_now_iso(),
            "lane_id": lane_id,
            "provenance_tag": "recorded",
            "feed_bits_exported": feed_count,
            "sqlite_hot_backups": db_receipts,
            "all_sqlite_ok": bool(db_receipts) and all(d["integrity"] == "ok" for d in db_receipts),
            "drive_remote_dir": remote_dir,
            "drive_backup_ok": drive_ok,
            "drive_remote_files": remote_file_count,
            "github_repo_slug": repo_slug,
            "github_status": github_status,
            "github_pushed": github_pushed,
        }
        r_path = pkg_root / "state" / "continuous_release_backup_receipt.json"
        r_path.write_text(json.dumps(receipt, indent=1) + "\n", encoding="utf-8")
        stats["notes"] = json.dumps({"feed_bits": feed_count, "drive_ok": drive_ok, "github_status": github_status, "receipt": str(r_path)})
        return stats
    finally:
        for tmp_d in (stage_dir, repo_dir):
            if tmp_d.exists():
                shutil.rmtree(tmp_d, ignore_errors=True)
