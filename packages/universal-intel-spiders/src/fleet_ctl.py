#!/usr/bin/env python3
"""Fleet control plane: status reports, HTML dashboard, sender check, and systemd unit generator."""
from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path
from typing import Any

PKG_ROOT = Path(__file__).resolve().parent.parent
if str(PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(PKG_ROOT))

from src.dispatcher import IntelDispatcher
from src.grid_config import NodeGrid, load_targets_grid
from src.state_ledger import StateLedger, utc_now_iso


def render_status_markdown(summary: dict[str, Any], targets_cfg: dict[str, Any]) -> str:
    now = utc_now_iso()
    lanes_meta = dict(targets_cfg.get("lanes") or {})
    lines = [
        "# Universal Persistent Spider Fleet Status",
        "",
        f"Updated: `{now}`",
        "",
        "## Totals",
        "",
        f"- Tracked sources in SQLite ledger: **{summary['tracked_sources']}**",
        f"- Total new/updated bits submitted: **{summary['total_submissions']}**",
        f"- Total existing-bit enrichments submitted: **{summary['total_enrichments']}**",
        f"- Total verified raw artifacts attached: **{summary['total_artifacts']}**",
        f"- Active demand seeds harvested (`/wanted.json` + `/todo.json`): **{summary['total_demand_seeds']}**",
        f"- Total spider lane runs completed: **{summary['total_runs']}**",
        f"- Live remote submission states: `{json.dumps(summary['submission_states'])}`",
        "",
        "## Persistent Lanes",
        "",
        "| Lane ID | Cadence | Runs | Scanned | Submitted | Enriched | Artifacts | Refused/Blocked | Last Run |",
        "|---|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    by_lane = {row["lane_id"]: row for row in list(summary.get("lanes") or [])}
    for lane_id, cfg in lanes_meta.items():
        row = by_lane.get(lane_id, {})
        lines.append(
            f"| `{lane_id}` | `{cfg.get('cadence_calendar', '')}` | {row.get('runs', 0)} | "
            f"{row.get('scanned', 0)} | {row.get('submitted', 0)} | {row.get('enriched', 0)} | "
            f"{row.get('artifacts', 0)} | {row.get('refused', 0)} | `{row.get('last_run', 'pending')}` |"
        )
    lines.append("")
    return "\n".join(lines)


def render_status_html(summary: dict[str, Any], targets_cfg: dict[str, Any]) -> str:
    now = utc_now_iso()
    lanes_meta = dict(targets_cfg.get("lanes") or {})
    by_lane = {row["lane_id"]: row for row in list(summary.get("lanes") or [])}
    rows_html = []
    for lane_id, cfg in lanes_meta.items():
        row = by_lane.get(lane_id, {})
        rows_html.append(
            "<tr>"
            f"<td><code>{html.escape(lane_id)}</code></td>"
            f"<td>{html.escape(str(cfg.get('cadence_calendar', '')))}</td>"
            f"<td>{int(row.get('runs', 0) or 0)}</td>"
            f"<td>{int(row.get('scanned', 0) or 0)}</td>"
            f"<td>{int(row.get('submitted', 0) or 0)}</td>"
            f"<td>{int(row.get('enriched', 0) or 0)}</td>"
            f"<td>{int(row.get('artifacts', 0) or 0)}</td>"
            f"<td>{int(row.get('refused', 0) or 0)}</td>"
            f"<td><code>{html.escape(str(row.get('last_run', 'pending')))}</code></td>"
            "</tr>"
        )
    states_json = html.escape(json.dumps(summary.get("submission_states") or {}))
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<link rel="icon" href="data:,">
<title>Universal Persistent Spider Fleet Dashboard</title>
<style>
  body {{ font-family: system-ui, -apple-system, sans-serif; margin: 28px auto; max-width: 1120px; padding: 0 20px; background: #f8fafc; color: #0f172a; }}
  h1 {{ margin-bottom: 4px; }}
  .meta {{ color: #475569; margin-bottom: 20px; }}
  .cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 12px; margin-bottom: 24px; }}
  .card {{ background: #ffffff; border: 1px solid #e2e8f0; border-radius: 10px; padding: 14px; }}
  .label {{ font-size: 12px; color: #64748b; text-transform: uppercase; letter-spacing: 0.04em; }}
  .val {{ font-size: 26px; font-weight: 700; margin-top: 4px; }}
  table {{ width: 100%; border-collapse: collapse; background: #ffffff; border: 1px solid #e2e8f0; border-radius: 10px; overflow: hidden; }}
  th, td {{ padding: 10px 12px; border-bottom: 1px solid #e2e8f0; text-align: left; font-size: 14px; }}
  th {{ background: #f1f5f9; font-weight: 600; }}
</style>
</head>
<body>
  <h1>Universal Persistent Spider Fleet</h1>
  <div class="meta">Updated: <code>{html.escape(now)}</code> | Live submission states: <code>{states_json}</code></div>
  <div class="cards">
    <div class="card"><div class="label">Tracked Sources</div><div class="val">{summary['tracked_sources']}</div></div>
    <div class="card"><div class="label">Bits Submitted</div><div class="val">{summary['total_submissions']}</div></div>
    <div class="card"><div class="label">Enrichments</div><div class="val">{summary['total_enrichments']}</div></div>
    <div class="card"><div class="label">Artifacts</div><div class="val">{summary['total_artifacts']}</div></div>
    <div class="card"><div class="label">Demand Seeds</div><div class="val">{summary['total_demand_seeds']}</div></div>
    <div class="card"><div class="label">Total Runs</div><div class="val">{summary['total_runs']}</div></div>
  </div>
  <table>
    <thead><tr><th>Lane</th><th>Cadence</th><th>Runs</th><th>Scanned</th><th>Submitted</th><th>Enriched</th><th>Artifacts</th><th>Refused</th><th>Last Run</th></tr></thead>
    <tbody>{''.join(rows_html)}</tbody>
  </table>
</body>
</html>
"""


def generate_systemd_units(targets_cfg: dict[str, Any], out_dir: Path) -> list[str]:
    """Generate persistent flock-guarded systemd user service and timer units for every lane."""
    out_dir.mkdir(parents=True, exist_ok=True)
    runner_py = PKG_ROOT / "src" / "spider_runner.py"
    ctl_py = PKG_ROOT / "src" / "fleet_ctl.py"
    created: list[str] = []

    for lane_id, cfg in dict(targets_cfg.get("lanes") or {}).items():
        slug = lane_id.replace("_", "-")
        unit_base = f"teleion-spider-{slug}"
        desc = str(cfg.get("description") or lane_id)
        cal = str(cfg.get("cadence_calendar") or "00/6:00:00")
        rand_sec = int(cfg.get("randomized_delay_sec", 0) or 0)
        lock_file = f"/tmp/{unit_base}.lock"

        svc = (
            f"[Unit]\n"
            f"Description=Teleion Persistent Spider ({lane_id}): {desc}\n"
            f"After=network-online.target\n\n"
            f"[Service]\n"
            f"Type=oneshot\n"
            f"Environment=PYTHONUNBUFFERED=1\n"
            f"WorkingDirectory={PKG_ROOT}\n"
            f"ExecStart=/usr/bin/flock -n {lock_file} /usr/bin/python3 {runner_py} --lane {lane_id}\n"
            f"ExecStartPost=-/usr/bin/python3 {ctl_py} render-status\n"
            f"Nice=12\n"
            f"IOSchedulingClass=idle\n"
            f"MemoryMax=512M\n"
            f"TimeoutStartSec=25min\n"
            f"NoNewPrivileges=yes\n"
        )
        tmr = (
            f"[Unit]\n"
            f"Description=Timer for Teleion Persistent Spider ({lane_id})\n\n"
            f"[Timer]\n"
            f"OnCalendar={cal}\n"
            f"RandomizedDelaySec={rand_sec}\n"
            f"Persistent=true\n\n"
            f"[Install]\n"
            f"WantedBy=timers.target\n"
        )
        (out_dir / f"{unit_base}.service").write_text(svc, encoding="utf-8")
        (out_dir / f"{unit_base}.timer").write_text(tmr, encoding="utf-8")
        created.append(f"{unit_base}.timer")

    dash_base = "teleion-spider-dashboard"
    dash_svc = (
        f"[Unit]\n"
        f"Description=Teleion Persistent Spider Fleet Dashboard and Status Refresher\n\n"
        f"[Service]\n"
        f"Type=oneshot\n"
        f"WorkingDirectory={PKG_ROOT}\n"
        f"ExecStart=/usr/bin/python3 {ctl_py} render-status\n"
        f"Nice=15\n"
        f"MemoryMax=256M\n"
        f"NoNewPrivileges=yes\n"
    )
    dash_tmr = (
        f"[Unit]\n"
        f"Description=Hourly Teleion Persistent Spider Fleet Dashboard Refresh\n\n"
        f"[Timer]\n"
        f"OnCalendar=hourly\n"
        f"Persistent=true\n\n"
        f"[Install]\n"
        f"WantedBy=timers.target\n"
    )
    (out_dir / f"{dash_base}.service").write_text(dash_svc, encoding="utf-8")
    (out_dir / f"{dash_base}.timer").write_text(dash_tmr, encoding="utf-8")
    created.append(f"{dash_base}.timer")
    return created


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Control plane for the universal persistent spider fleet.")
    parser.add_argument("command", choices=["status", "render-status", "register-sender", "gen-systemd"])
    parser.add_argument("--systemd-out", default=str(PKG_ROOT / "systemd"))
    parser.add_argument("--fleet-grid", default=str(PKG_ROOT / "config" / "spider_fleet_grid.json"))
    parser.add_argument("--targets-grid", default=str(PKG_ROOT / "config" / "spider_targets_grid.json"))
    parser.add_argument("--db", default=str(PKG_ROOT / "state" / "spider_fleet.sqlite"))
    args = parser.parse_args(argv)

    grid = NodeGrid.from_file(Path(args.fleet_grid))
    targets_cfg = load_targets_grid(Path(args.targets_grid))
    db_path = Path(args.db)

    if args.command == "gen-systemd":
        timers = generate_systemd_units(targets_cfg, Path(args.systemd_out))
        print(json.dumps({"ok": True, "timers": timers}, indent=1))
        return 0

    ledger = StateLedger(db_path, grid)
    try:
        if args.command == "register-sender":
            disp = IntelDispatcher(grid, ledger)
            handle = disp.ensure_sender_key()
            mine = disp.fetch_mine()
            print(json.dumps({
                "ok": True,
                "handle": handle,
                "queue_room": mine.get("queue_room"),
                "limit": mine.get("limit"),
                "existing_bits": len(mine.get("bits") or []),
            }, indent=1))
            return 0

        summary = ledger.summary_stats()
        if args.command == "render-status":
            md_path = PKG_ROOT / "state" / "SPIDER_FLEET_STATUS.md"
            html_path = PKG_ROOT / "state" / "fleet_dashboard.html"
            md_path.parent.mkdir(parents=True, exist_ok=True)
            md_path.write_text(render_status_markdown(summary, targets_cfg), encoding="utf-8")
            html_path.write_text(render_status_html(summary, targets_cfg), encoding="utf-8")
            print(json.dumps({"ok": True, "md": str(md_path), "html": str(html_path), "summary": summary}, indent=1))
            return 0

        print(json.dumps(summary, indent=1))
        return 0
    finally:
        ledger.close()


if __name__ == "__main__":
    raise SystemExit(main())
