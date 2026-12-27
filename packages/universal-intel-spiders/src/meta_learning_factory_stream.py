"""Persistent Meta-Learning, Skill Synthesis & Intelligence/Text Factory Stream (Stream 16).

Periodically mines spider_fleet.sqlite, durable_queue.sqlite, hybrid_rag_graph.sqlite,
and continuous improver ledgers via universal-domain-harness/src/meta_learning_factory.py,
persists bi-temporal meta-learnings into meta_learning_memory, synthesizes/evolves
verified SKILL.md packages, forges primary-source field guides and Intel bit drafts,
and runs meta_artifact_and_skill_probe verification on every generated artifact.

Zero hardcoded magic numeric literals and strictly domain-agnostic symbol names.
"""
from __future__ import annotations

import importlib.util
import json
import sys
import types
from pathlib import Path
from typing import Any

from .dispatcher import IntelDispatcher
from .evaluator import LocalBitEvaluator
from .grid_config import NodeGrid
from .http_client import PoliteHttpClient
from .state_ledger import StateLedger, utc_now_iso


def _load_meta_factory_modules(harness_root: Path) -> tuple[Any, Any, Any, dict[str, Any]]:
    alias = "_udh_meta_factory_pkg"
    if alias not in sys.modules:
        pkg = types.ModuleType(alias)
        pkg.__path__ = [str(harness_root / "src")]
        sys.modules[alias] = pkg
        for mod_name in ("grid_kernel", "hybrid_rag_graph", "meta_learning_factory", "verifiers"):
            spec = importlib.util.spec_from_file_location(
                f"{alias}.{mod_name}",
                harness_root / "src" / f"{mod_name}.py",
            )
            assert spec is not None and spec.loader is not None
            mod = importlib.util.module_from_spec(spec)
            sys.modules[f"{alias}.{mod_name}"] = mod
            spec.loader.exec_module(mod)
    gk = sys.modules[f"{alias}.grid_kernel"]
    mf = sys.modules[f"{alias}.meta_learning_factory"]
    vf = sys.modules[f"{alias}.verifiers"]
    h_grid = gk.NodeGrid.from_file(harness_root / "config" / "harness_kernel_grid.json")
    meta_cfg = json.loads((harness_root / "config" / "meta_learning_grid.json").read_text(encoding="utf-8"))
    return mf, vf, h_grid, meta_cfg


def run_meta_learning_factory_stream(
    lane_id: str,
    lane_cfg: dict[str, Any],
    grid: NodeGrid,
    ledger: StateLedger,
    http: PoliteHttpClient,
    evaluator: LocalBitEvaluator,
    dispatcher: IntelDispatcher,
) -> dict[str, Any]:
    """Execute one complete deterministic meta-learning, skill synthesis, and text forging cycle."""
    from .streams import _new_stats

    pkg_root = Path(__file__).resolve().parent.parent
    harness_root = pkg_root.parent / "universal-domain-harness"
    stats = _new_stats()

    mf, vf, h_grid, meta_cfg = _load_meta_factory_modules(harness_root)
    ledger_rep = mf.extract_meta_learnings(harness_root, h_grid, meta_cfg, persist_to_rag=True)
    skills_rep = mf.synthesize_validated_skills(harness_root, h_grid, meta_cfg, ledger_report=ledger_rep)
    forge_rep = mf.forge_intel_and_text_artifacts(harness_root, h_grid, meta_cfg, ledger_report=ledger_rep)

    probe_out = harness_root / "generated_artifacts" / "verification"
    p_ledger = vf.run_meta_artifact_and_skill_probe(Path(ledger_rep["artifacts"]["ledger_json"]), probe_out, h_grid)
    p_skills = vf.run_meta_artifact_and_skill_probe(Path(skills_rep["manifest_path"]), probe_out, h_grid)
    p_forge = vf.run_meta_artifact_and_skill_probe(Path(forge_rep["manifest_path"]), probe_out, h_grid)

    skill_checks = [
        vf.run_meta_artifact_and_skill_probe(Path(s["skill_path"]), probe_out, h_grid)
        for s in list(skills_rep.get("skills") or [])
    ]
    all_passed = (
        bool(p_ledger["passed"])
        and bool(p_skills["passed"])
        and bool(p_forge["passed"])
        and bool(skill_checks)
        and all(bool(sc["passed"]) for sc in skill_checks)
    )

    stats["scanned"] = (
        int(ledger_rep["metrics"]["learnings_count"])
        + int(skills_rep["metrics"]["skills_synthesized"])
        + int(forge_rep["metrics"]["field_guides_written"])
        + int(forge_rep["metrics"]["intel_drafts_written"])
    )
    stats["changed"] = int(skills_rep["metrics"]["skills_synthesized"]) + int(forge_rep["metrics"]["field_guides_written"])
    stats["local_passed"] = sum(1 for sc in skill_checks if sc["passed"])

    receipt = {
        "schema_id": "universal.meta_learning_stream_receipt.v1",
        "generated_at": utc_now_iso(),
        "lane_id": lane_id,
        "all_verified": all_passed,
        "provenance_tag": str(ledger_rep.get("provenance_tag", "recorded")),
        "ledger_metrics": ledger_rep["metrics"],
        "skills_metrics": skills_rep["metrics"],
        "forge_metrics": forge_rep["metrics"],
        "probes": {
            "ledger_probe_score": p_ledger["score"],
            "skills_manifest_probe_score": p_skills["score"],
            "forge_manifest_probe_score": p_forge["score"],
            "individual_skills_passed": stats["local_passed"],
            "individual_skills_total": len(skill_checks),
        },
        "artifacts": {
            "ledger_json": ledger_rep["artifacts"]["ledger_json"],
            "digest_md": ledger_rep["artifacts"]["digest_md"],
            "skills_manifest_json": skills_rep["manifest_path"],
            "forge_manifest_json": forge_rep["manifest_path"],
        },
    }

    r_path = pkg_root / "state" / "meta_learning_factory_receipt.json"
    r_path.write_text(json.dumps(receipt, indent=1) + "\n", encoding="utf-8")

    md_lines = [
        "# Autonomous Meta-Learning, Skill & Text Factory Status",
        "",
        f"- **Generated (UTC):** `{receipt['generated_at']}`",
        f"- **All Probes Verified:** `{all_passed}`",
        f"- **Extracted Meta-Learnings:** `{ledger_rep['metrics']['learnings_count']}` (RAG nodes written: `{ledger_rep['metrics']['rag_nodes_written']}`, edges: `{ledger_rep['metrics']['rag_edges_written']}`)",
        f"- **Verified Skills Synthesized:** `{stats['local_passed']}/{len(skill_checks)}` (`skills_manifest_probe_score={p_skills['score']}`)",
        f"- **Field Guides Forged:** `{forge_rep['metrics']['field_guides_written']}`, **Intel Drafts:** `{forge_rep['metrics']['intel_drafts_written']}`, **Queue Graduation Proposals:** `{forge_rep['metrics']['graduation_proposals']}`",
        f"- **Ledger Artifact:** `{ledger_rep['artifacts']['ledger_json']}`",
        f"- **Skills Manifest:** `{skills_rep['manifest_path']}`",
        f"- **Forge Manifest:** `{forge_rep['manifest_path']}`",
        "",
    ]
    md_path = pkg_root / "state" / "META_LEARNING_FACTORY_STATUS.md"
    md_path.write_text("\n".join(md_lines), encoding="utf-8")

    stats["notes"] = json.dumps({"all_verified": all_passed, "receipt_path": str(r_path), "md_path": str(md_path)})
    return stats
