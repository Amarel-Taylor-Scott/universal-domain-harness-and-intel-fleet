"""OpenCode CLI session runner and overlay installer for forked continuous harnesses."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

from .grid_kernel import NodeGrid


def install_opencode_fork_overlay(pkg_root: Path, workspace_dir: Path) -> dict[str, Any]:
    """Install the forked .opencode/ config, agents, and plugin overlay into a target project."""
    src_overlay = pkg_root / "opencode_fork" / ".opencode"
    dst_overlay = workspace_dir / ".opencode"
    copied: list[str] = []
    for item in sorted(src_overlay.rglob("*")):
        if item.is_dir():
            continue
        rel = item.relative_to(src_overlay)
        dst = dst_overlay / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(item, dst)
        copied.append(str(dst))
    root_cfg = workspace_dir / "opencode.json"
    if not root_cfg.exists() and (src_overlay / "opencode.jsonc").exists():
        shutil.copy2(src_overlay / "opencode.jsonc", root_cfg)
        copied.append(str(root_cfg))
    return {"ok": True, "overlay_dir": str(dst_overlay), "files_installed": copied}


def build_improvement_prompt(
    profile_cfg: dict[str, Any],
    track: dict[str, Any],
    target_relpath: str,
    pass_index: int,
    last_eval: dict[str, Any],
    recent_lessons: list[dict[str, Any]],
) -> str:
    """Build a crisp, metric-grounded iterative prompt for an OpenCode continuous agent pass."""
    failed_checks = [k for k, v in dict(last_eval.get("checks") or {}).items() if not v]
    metrics_str = json.dumps(last_eval.get("metrics") or {})
    diags = list(last_eval.get("diagnostics") or [])
    lessons_lines = [
        f"- [{x['outcome']}] ({x['track_id']}): {x['lesson_text']}"
        for x in recent_lessons
    ]
    lessons_block = "\n".join(lessons_lines) if lessons_lines else "- None yet."
    return (
        f"Continuous Improvement Pass {pass_index} | Track: {track['label']} ({track['track_id']})\n"
        f"Target file: {target_relpath}\n"
        f"Objective: {track['focus']}\n\n"
        f"Current Independent Verification State:\n"
        f"- Probe score: {last_eval.get('score', 0)}/100 (passed={last_eval.get('passed', False)})\n"
        f"- Failed checks: {failed_checks}\n"
        f"- Metrics: {metrics_str}\n"
        f"- Diagnostics: {diags}\n\n"
        f"Lessons from Prior Passes (never repeat reverted mistakes):\n{lessons_block}\n\n"
        "Instructions:\n"
        "1. First call MCP tool harness_preflight or harness_explore_relations if you need concrete patterns or ideas.\n"
        "2. Edit the target directly to make a substantial, visible, measurable upgrade on this track.\n"
        "3. Keep zero console/runtime errors, zero em dashes, and zero hardcoded unrelated clutter.\n"
        "4. Return a concise 2-sentence summary of what you upgraded."
    )


def run_opencode_pass(
    workspace_dir: Path,
    agent_name: str,
    prompt: str,
    grid: NodeGrid,
    session_id: str = "",
    model_override: str = "",
) -> dict[str, Any]:
    """Execute one non-interactive OpenCode run pass against workspace_dir using a forked agent."""
    binary = str(grid.get("opencode_binary"))
    if not Path(binary).exists():
        resolved = shutil.which("opencode") or binary
        binary = resolved
    cmd = [
        binary,
        "run",
        "--agent",
        agent_name,
        "--auto",
        "--format",
        "json",
        "--standalone",
    ]
    if session_id:
        cmd.extend(["--session", session_id])
    if model_override:
        cmd.extend(["--model", model_override])
    cmd.append(prompt)

    proc = subprocess.run(
        cmd,
        cwd=str(workspace_dir),
        capture_output=True,
        text=True,
        timeout=grid.get_int("subprocess_timeout_seconds"),
        check=False,
    )
    discovered_session = session_id
    output_summary = ""
    for line in proc.stdout.splitlines():
        line_s = line.strip()
        if not line_s.startswith("{"):
            continue
        try:
            ev = json.loads(line_s)
            sid = ev.get("sessionID") or ev.get("session_id") or (ev.get("session") or {}).get("id")
            if sid and not discovered_session:
                discovered_session = str(sid)
            txt = ev.get("text") or (ev.get("part") or {}).get("text")
            if isinstance(txt, str) and txt.strip():
                output_summary = txt.strip()
        except Exception:
            continue
    return {
        "ok": proc.returncode == 0,
        "returncode": proc.returncode,
        "session_id": discovered_session,
        "summary": output_summary or proc.stdout.strip()[-grid.get_int("analog_scale_max") :],
        "stderr": proc.stderr.strip(),
    }
