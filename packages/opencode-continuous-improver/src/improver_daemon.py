#!/usr/bin/env python3
"""Persistent OpenCode-Forked Continuous Investigator & Iterative Improver Daemon CLI.

Loops across declared improvement tracks (polygons, surfaces/textures, lighting, feel/audio,
gameplay ideas, or investigation hypotheses), runs independent Maker != Checker probes after
every edit, commits monotonic improvements in git, automatically rolls back regressions,
records lessons in SQLite WAL, and generates systemd --user units for multi-day operation.

Zero hardcoded magic numeric literals and strictly domain-agnostic symbol names.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
import time
import types
from pathlib import Path
from typing import Any, Callable

PKG_ROOT = Path(__file__).resolve().parent.parent
if str(PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(PKG_ROOT))

from src.grid_kernel import NodeGrid
from src.improvement_ledger import ImprovementLedger
from src.opencode_driver import build_improvement_prompt, install_opencode_fork_overlay, run_opencode_pass
from src.workspace_checkpoint import WorkspaceCheckpointManager


def _load_verifier_module(grid: NodeGrid) -> tuple[Any, Any]:
    """Load universal-domain-harness verifiers under an isolated package alias to avoid src collisions."""
    harness_root = Path(str(grid.get("harness_package_root")))
    pkg_alias = "_udh_verifiers_pkg"
    if pkg_alias not in sys.modules:
        pkg = types.ModuleType(pkg_alias)
        pkg.__path__ = [str(harness_root / "src")]
        sys.modules[pkg_alias] = pkg
        for mod_name in ("grid_kernel", "domain_verification_probes", "frontier_systems_probes", "advanced_systems_probes", "spatiotemporal_5w1h_engine", "verbatim_transcript_engine", "benchmark_runner_engine", "verifiers"):
            spec = importlib.util.spec_from_file_location(
                f"{pkg_alias}.{mod_name}",
                harness_root / "src" / f"{mod_name}.py",
            )
            assert spec is not None and spec.loader is not None
            mod = importlib.util.module_from_spec(spec)
            sys.modules[f"{pkg_alias}.{mod_name}"] = mod
            spec.loader.exec_module(mod)
    gk_mod = sys.modules[f"{pkg_alias}.grid_kernel"]
    vf_mod = sys.modules[f"{pkg_alias}.verifiers"]
    h_grid = gk_mod.NodeGrid.from_file(harness_root / "config" / "harness_kernel_grid.json")
    return (vf_mod.VERIFIER_REGISTRY, vf_mod.build_contact_sheet), h_grid


def compute_composite_quality(eval_result: dict[str, Any], grid: NodeGrid) -> float:
    """Compute a smooth continuous quality metric combining probe pass score + visual/metric richness."""
    base = float(eval_result.get("score") or 0.0)
    metrics = dict(eval_result.get("metrics") or {})
    bonus = 0.0
    if "entropy_bits" in metrics:
        bonus += float(metrics.get("entropy_bits") or 0.0) * grid.get_float("entropy_weight_points")
    if "edge_density" in metrics:
        bonus += float(metrics.get("edge_density") or 0.0) * grid.get_float("edge_density_weight_points")
    if "dynamic_range" in metrics:
        bonus += float(metrics.get("dynamic_range") or 0.0) * grid.get_float("dynamic_range_weight_points")
    return base + bonus


def evaluate_target(probe_name: str, target_path: Path, out_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    (registry, _sheet_fn), h_grid = _load_verifier_module(grid)
    probe_fn = registry[probe_name]
    res = probe_fn(target_path, out_dir, h_grid)
    res["composite_quality"] = compute_composite_quality(res, grid)
    return res


def should_keep_pass(
    before_eval: dict[str, Any],
    after_eval: dict[str, Any],
    grid: NodeGrid,
) -> tuple[bool, str]:
    """Monotonic Maker != Checker gate: never accept regressions or new runtime errors."""
    after_checks = dict(after_eval.get("checks") or {})
    for err_key in ("zero_console_errors", "zero_page_errors", "zero_failed_requests"):
        if err_key in after_checks and not after_checks[err_key]:
            return False, f"regression_{err_key}"

    score_b = float(before_eval.get("score") or 0.0)
    score_a = float(after_eval.get("score") or 0.0)
    if score_a < score_b:
        return False, "probe_score_regressed"

    comp_b = float(before_eval.get("composite_quality") or 0.0)
    comp_a = float(after_eval.get("composite_quality") or 0.0)
    min_delta = grid.get_float("min_score_delta_to_keep")
    if (comp_a - comp_b) >= min_delta or score_a > score_b:
        return True, "monotonic_improvement"

    # Tiebreak on finer visual richness when discrete check score is already maxed
    mb = dict(before_eval.get("metrics") or {})
    ma = dict(after_eval.get("metrics") or {})
    ent_gain = float(ma.get("entropy_bits", 0.0)) - float(mb.get("entropy_bits", 0.0))
    edge_gain = float(ma.get("edge_density", 0.0)) - float(mb.get("edge_density", 0.0))
    if ent_gain >= grid.get_float("min_entropy_tiebreak_delta") or edge_gain >= grid.get_float("min_edge_tiebreak_delta"):
        return True, "visual_richness_gain"
    return False, "insufficient_improvement_delta"


def select_next_track_adaptive(
    tracks: list[dict[str, Any]],
    pass_idx: int,
    yield_stats: dict[str, dict[str, Any]],
    grid: NodeGrid,
) -> dict[str, Any]:
    """Select next track using round-robin baseline plus automatic deprioritization of stalled tracks."""
    if not tracks:
        raise ValueError("No improvement tracks configured")
    stall_cap = grid.get_int("max_stalled_passes_before_pivot")
    default_track = tracks[(pass_idx - 1) % len(tracks)]
    d_stat = yield_stats.get(str(default_track["track_id"]), {})
    if int(d_stat.get("reverted", 0)) < stall_cap or int(d_stat.get("kept", 0)) > 0:
        return default_track
    # Pivot away from a track that only reverts toward the highest-yield unblocked track
    ranked = sorted(
        tracks,
        key=lambda tr: (
            int(yield_stats.get(str(tr["track_id"]), {}).get("reverted", 0)) >= stall_cap
            and int(yield_stats.get(str(tr["track_id"]), {}).get("kept", 0)) == 0,
            -float(yield_stats.get(str(tr["track_id"]), {}).get("avg_delta", 0.0)),
        ),
    )
    return ranked[0]


def run_improvement_campaign(
    campaign_id: str,
    profile_id: str,
    workspace_dir: Path,
    target_relpath: str,
    grid: NodeGrid,
    tracks_doc: dict[str, Any],
    db_path: Path,
    *,
    max_passes: int | None = None,
    executor_mode: str = "opencode",
    model_override: str = "",
    custom_mutator: Callable[[int, dict[str, Any], Path, dict[str, Any]], str] | None = None,
) -> dict[str, Any]:
    """Run a persistent, git-checkpointed, rollback-guarded iterative improvement campaign."""
    profiles = dict(tracks_doc.get("profiles") or {})
    if profile_id not in profiles:
        raise KeyError(f"Unknown improvement profile: {profile_id}")
    profile_cfg = profiles[profile_id]
    tracks = list(profile_cfg.get("tracks") or [])
    probe_name = str(profile_cfg["verifier_probe"])
    agent_name = str(profile_cfg["opencode_agent"])

    install_opencode_fork_overlay(PKG_ROOT, workspace_dir)
    ckpt = WorkspaceCheckpointManager(workspace_dir, grid)
    base_commit = ckpt.ensure_git_initialized()
    target_path = workspace_dir / target_relpath
    runs_dir = workspace_dir / ".improver_runs" / campaign_id
    runs_dir.mkdir(parents=True, exist_ok=True)

    ledger = ImprovementLedger(db_path, grid)
    try:
        camp = ledger.ensure_campaign(campaign_id, profile_id, str(workspace_dir), target_relpath)
        current_eval = evaluate_target(probe_name, target_path, runs_dir / "pass_00_baseline", grid)
        screenshots: list[Path] = []
        base_shot = str((current_eval.get("artifacts") or {}).get("capture_png") or "")
        if base_shot and Path(base_shot).exists():
            screenshots.append(Path(base_shot))

        if int(camp["passes_completed"]) == 0:
            ledger.record_iteration(
                campaign_id,
                0,
                "baseline",
                "baseline",
                "baseline",
                float(current_eval["score"]),
                float(current_eval["score"]),
                float(current_eval["composite_quality"]),
                float(current_eval["composite_quality"]),
                bool(current_eval["passed"]),
                base_commit,
                base_shot,
                dict(current_eval.get("metrics") or {}),
                list(current_eval.get("diagnostics") or []),
                "Initial baseline measurement before iterative passes.",
            )
            ledger.update_campaign(campaign_id, best_score=float(current_eval["composite_quality"]))

        passes_limit = int(max_passes if max_passes is not None else grid.get_int("max_passes_per_campaign"))
        stall_limit = grid.get_int("max_stalled_passes_before_pivot")
        cooldown_s = grid.get_int("pass_cooldown_seconds")
        rollback_enabled = grid.get_bool("rollback_on_regression")
        session_id = str(camp.get("opencode_session_id") or "")
        stalled = int(camp.get("stalled_passes") or 0)
        start_pass = int(camp.get("passes_completed") or 0)

        pass_summaries: list[dict[str, Any]] = []
        for step_offset in range(passes_limit):
            pass_idx = start_pass + step_offset + 1
            yield_stats = ledger.track_yield_stats(campaign_id)
            track = select_next_track_adaptive(tracks, pass_idx, yield_stats, grid)
            track_id = str(track["track_id"])
            lessons = ledger.recent_lessons(campaign_id)
            prompt = build_improvement_prompt(profile_cfg, track, target_relpath, pass_idx, current_eval, lessons)

            exec_summary = ""
            if custom_mutator is not None:
                exec_summary = str(custom_mutator(pass_idx, track, target_path, current_eval) or "")
            elif executor_mode == "opencode":
                oc = run_opencode_pass(workspace_dir, agent_name, prompt, grid, session_id=session_id, model_override=model_override)
                session_id = str(oc.get("session_id") or session_id)
                exec_summary = str(oc.get("summary") or "")
            else:
                raise ValueError(f"Unsupported executor_mode without custom_mutator: {executor_mode}")

            after_eval = evaluate_target(probe_name, target_path, runs_dir / f"pass_{pass_idx:02d}_{track_id}", grid)
            keep, reason = should_keep_pass(current_eval, after_eval, grid)
            after_shot = str((after_eval.get("artifacts") or {}).get("capture_png") or "")

            if keep:
                commit_sha = ckpt.commit_checkpoint(
                    f"improve(pass {pass_idx}, {track_id}): score {current_eval['score']}->{after_eval['score']} ({reason})"
                )
                decision = "kept"
                stalled = 0
                ledger.add_lesson(
                    campaign_id,
                    track_id,
                    "kept",
                    f"Pass {pass_idx} improved score {current_eval['score']}->{after_eval['score']} (composite {current_eval['composite_quality']:.1f}->{after_eval['composite_quality']:.1f}): {exec_summary}",
                )
                if after_shot and Path(after_shot).exists():
                    screenshots.append(Path(after_shot))
                prev_score = float(current_eval["score"])
                prev_comp = float(current_eval["composite_quality"])
                current_eval = after_eval
            else:
                if rollback_enabled:
                    ckpt.rollback_uncommitted()
                commit_sha = ckpt.current_head()
                decision = "reverted"
                stalled += 1
                ledger.add_lesson(
                    campaign_id,
                    track_id,
                    "reverted",
                    f"Pass {pass_idx} reverted ({reason}): score {current_eval['score']}->{after_eval['score']}; diagnostics={after_eval.get('diagnostics')}",
                )
                prev_score = float(current_eval["score"])
                prev_comp = float(current_eval["composite_quality"])

            ledger.record_iteration(
                campaign_id,
                pass_idx,
                track_id,
                executor_mode if custom_mutator is None else "mutator",
                decision,
                prev_score,
                float(after_eval["score"]),
                prev_comp,
                float(after_eval["composite_quality"]),
                bool(after_eval["passed"]),
                commit_sha,
                after_shot,
                dict(after_eval.get("metrics") or {}),
                list(after_eval.get("diagnostics") or []),
                exec_summary or reason,
            )
            ledger.update_campaign(
                campaign_id,
                opencode_session_id=session_id,
                best_score=float(current_eval["composite_quality"]),
                passes_completed=pass_idx,
                stalled_passes=stalled,
            )
            pass_summaries.append({
                "pass_index": pass_idx,
                "track_id": track_id,
                "decision": decision,
                "reason": reason,
                "score_before": prev_score,
                "score_after": float(after_eval["score"]),
                "composite_before": prev_comp,
                "composite_after": float(after_eval["composite_quality"]),
                "git_commit": commit_sha,
            })
            if stalled >= stall_limit:
                ledger.add_lesson(campaign_id, track_id, "pivot", "Stall patience reached; pivoting track sequence on next wake.")
            if cooldown_s > 0 and step_offset + 1 < passes_limit:
                time.sleep(cooldown_s)

        (_reg, sheet_fn), h_grid = _load_verifier_module(grid)
        sheet_path = ""
        if screenshots:
            sheet_path = sheet_fn(screenshots, runs_dir / "progression_contact_sheet.png", h_grid)

        report = ledger.campaign_report(campaign_id)
        report["passes_this_run"] = pass_summaries
        report["progression_contact_sheet"] = sheet_path
        (runs_dir / "campaign_report.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
        return report
    finally:
        ledger.close()


def generate_systemd_units(
    campaign_id: str,
    profile_id: str,
    workspace_dir: Path,
    target_relpath: str,
    grid: NodeGrid,
    out_dir: Path,
) -> dict[str, Any]:
    """Generate persistent systemd --user service and timer units for continuous overnight/multi-week campaigns."""
    out_dir.mkdir(parents=True, exist_ok=True)
    interval_min = grid.get_int("systemd_interval_minutes")
    unit_base = f"opencode-improver-{campaign_id.replace('_', '-')}"
    svc_path = out_dir / f"{unit_base}.service"
    tmr_path = out_dir / f"{unit_base}.timer"
    svc_text = (
        "[Unit]\n"
        f"Description=OpenCode Continuous Improver ({campaign_id} / {profile_id})\n"
        "After=network-online.target\n\n"
        "[Service]\n"
        "Type=oneshot\n"
        f"ExecStart=/usr/bin/python3 {PKG_ROOT / 'src' / 'improver_daemon.py'} run "
        f"--campaign-id {campaign_id} --profile {profile_id} "
        f"--workspace {workspace_dir} --target {target_relpath} --passes 1\n"
    )
    tmr_text = (
        "[Unit]\n"
        f"Description=Persistent timer for OpenCode Continuous Improver ({campaign_id})\n\n"
        "[Timer]\n"
        f"OnUnitActiveSec={interval_min}m\n"
        "Persistent=true\n\n"
        "[Install]\n"
        "WantedBy=timers.target\n"
    )
    svc_path.write_text(svc_text, encoding="utf-8")
    tmr_path.write_text(tmr_text, encoding="utf-8")
    return {"ok": True, "service": str(svc_path), "timer": str(tmr_path), "interval_minutes": interval_min}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="OpenCode-forked persistent continuous investigator and improver CLI.")
    parser.add_argument("command", choices=["install-overlay", "run", "status", "gen-systemd"])
    parser.add_argument("--campaign-id", default="default_campaign")
    parser.add_argument("--profile", default="surface_and_geometry_polisher")
    parser.add_argument("--workspace", required=True)
    parser.add_argument("--target", default="index.html")
    parser.add_argument("--passes", type=int, default=None)
    parser.add_argument("--model", default="")
    parser.add_argument("--db", default=str(PKG_ROOT / "state" / "improvement_ledger.sqlite"))
    parser.add_argument("--systemd-out", default=str(Path.home() / ".config" / "systemd" / "user"))
    parser.add_argument("--grid", default=str(PKG_ROOT / "config" / "continuous_improver_grid.json"))
    parser.add_argument("--tracks", default=str(PKG_ROOT / "config" / "improvement_tracks_grid.json"))
    args = parser.parse_args(argv)

    grid = NodeGrid.from_file(Path(args.grid))
    tracks_doc = json.loads(Path(args.tracks).read_text(encoding="utf-8"))
    ws = Path(args.workspace).resolve()

    if args.command == "install-overlay":
        print(json.dumps(install_opencode_fork_overlay(PKG_ROOT, ws), indent=1))
        return 0
    if args.command == "status":
        ledger = ImprovementLedger(Path(args.db), grid)
        try:
            print(json.dumps(ledger.campaign_report(args.campaign_id), indent=1))
            return 0
        finally:
            ledger.close()
    if args.command == "gen-systemd":
        print(json.dumps(generate_systemd_units(args.campaign_id, args.profile, ws, args.target, grid, Path(args.systemd_out)), indent=1))
        return 0
    if args.command == "run":
        res = run_improvement_campaign(
            args.campaign_id,
            args.profile,
            ws,
            args.target,
            grid,
            tracks_doc,
            Path(args.db),
            max_passes=args.passes,
            model_override=args.model,
        )
        print(json.dumps(res, indent=1))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
