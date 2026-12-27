"""Universal 6-stage retrieval-first, headless-verified domain harness engine."""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path
from typing import Any

from .grid_kernel import NodeGrid, ProfileRegistry
from .preflight_client import PreflightRetriever
from .verifiers import VERIFIER_REGISTRY
from .writeback_client import WritebackPublisher


def utc_now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


class UniversalHarnessEngine:
    """Executes preflight, brief synthesis, headless verification, receipts, and opt-in writeback."""

    def __init__(self, kernel_grid: NodeGrid, registry: ProfileRegistry) -> None:
        self.kernel_grid = kernel_grid
        self.registry = registry

    def _effective_grid(self, profile_cfg: dict[str, Any]) -> NodeGrid:
        return self.kernel_grid.clone_with_overrides(profile_cfg.get("threshold_overrides"))

    def run_preflight(
        self,
        profile_name: str,
        task_prompt: str,
        private_org_brain_url: str = "",
        private_org_brain_key: str = "",
    ) -> dict[str, Any]:
        pid, pcfg = self.registry.resolve(profile_name)
        eff_grid = self._effective_grid(pcfg)
        retriever = PreflightRetriever(eff_grid)
        bundle = retriever.retrieve_bundle(
            pcfg,
            task_prompt=task_prompt,
            private_org_brain_url=private_org_brain_url,
            private_org_brain_key=private_org_brain_key,
        )
        return {
            "profile_id": pid,
            "alias": pcfg.get("alias", ""),
            "display_name": pcfg.get("display_name", pid),
            "timestamp_utc": utc_now_iso(),
            "preflight": bundle,
        }

    def build_synthesis_brief(
        self,
        profile_name: str,
        task_prompt: str,
        preflight_result: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        pid, pcfg = self.registry.resolve(profile_name)
        pf = preflight_result or self.run_preflight(pid, task_prompt)
        pf_bundle = dict(pf.get("preflight") or {})
        buckets = dict(pf_bundle.get("buckets") or {})

        lines = [
            f"# {pcfg.get('display_name', pid)} Execution Brief",
            "",
            f"Profile: `{pid}` (`{pcfg.get('alias', '')}`)",
            f"Task: {task_prompt}",
            f"Preflight Grounding Score: {pf_bundle.get('preflight_score', 0)} / {self.kernel_grid.get_int('analog_scale_max')}",
            "",
            "## Mandatory Synthesis Rules",
        ]
        for rule in list(pcfg.get("synthesis_rules") or []):
            lines.append(f"- {rule}")
        lines.append("")
        lines.append("## Retrieved Grounding References")
        for bname, items in buckets.items():
            if not items:
                continue
            lines.append(f"### {bname}")
            for it in items:
                lines.append(f"- **{it.get('title', '')}** (level {it.get('level', 0)}): {it.get('short', '')} [{it.get('link', '')}]")
        lines.append("")
        lines.append("## Automated Verification Gates Required Before Shipping")
        for vname in list(pcfg.get("verifiers") or []):
            lines.append(f"- `{vname}`")
        lines.append("")

        brief_md = "\n".join(lines).replace(" \u2014 ", ", ").replace("\u2014", ", ")
        return {
            "profile_id": pid,
            "alias": pcfg.get("alias", ""),
            "display_name": pcfg.get("display_name", pid),
            "preflight_score": pf_bundle.get("preflight_score", 0),
            "required_deliverables": list(pcfg.get("required_deliverables") or []),
            "verifiers": list(pcfg.get("verifiers") or []),
            "brief_markdown": brief_md,
        }

    def run_verification(
        self,
        profile_name: str,
        target_path: Path,
        output_dir: Path,
        verifier_override: list[str] | None = None,
    ) -> dict[str, Any]:
        pid, pcfg = self.registry.resolve(profile_name)
        eff_grid = self._effective_grid(pcfg)
        verifiers = list(verifier_override) if verifier_override else list(pcfg.get("verifiers") or [])

        results: list[dict[str, Any]] = []
        diagnostics: list[str] = []
        for vname in verifiers:
            fn = VERIFIER_REGISTRY.get(vname)
            if fn is None:
                results.append({"probe": vname, "passed": False, "score": 0, "diagnostics": [f"Unknown probe {vname}"]})
                diagnostics.append(f"Unknown probe {vname}")
                continue
            try:
                res = fn(target_path, output_dir, eff_grid)
            except Exception as exc:
                res = {
                    "probe": vname,
                    "target": str(target_path),
                    "passed": False,
                    "score": 0,
                    "diagnostics": [f"Probe raised {type(exc).__name__}: {exc}"],
                }
            results.append(res)
            diagnostics.extend(list(res.get("diagnostics") or []))

        all_passed = bool(results) and all(bool(r.get("passed")) for r in results)
        avg_score = int(round(sum(int(r.get("score", 0)) for r in results) / float(max(1, len(results))))) if results else 0
        usable_floor = eff_grid.get_int("usable_confidence_floor")
        return {
            "profile_id": pid,
            "alias": pcfg.get("alias", ""),
            "display_name": pcfg.get("display_name", pid),
            "target": str(target_path),
            "timestamp_utc": utc_now_iso(),
            "passed": all_passed,
            "usable": avg_score >= usable_floor,
            "verification_score": avg_score,
            "usable_floor": usable_floor,
            "probe_results": results,
            "repair_diagnostics": diagnostics,
        }

    def run_full_cycle(
        self,
        profile_name: str,
        task_prompt: str,
        target_path: Path,
        output_dir: Path,
        skip_preflight: bool = False,
        writeback_candidate: dict[str, Any] | None = None,
        execute_live_writeback: bool = False,
    ) -> dict[str, Any]:
        """Run all 6 stages end-to-end and write a receipt JSON file into output_dir."""
        pid, pcfg = self.registry.resolve(profile_name)
        eff_grid = self._effective_grid(pcfg)
        output_dir.mkdir(parents=True, exist_ok=True)

        if skip_preflight:
            preflight_out = {
                "profile_id": pid,
                "preflight": {"preflight_score": 0, "total_unique_hits": 0, "buckets": {}},
            }
        else:
            preflight_out = self.run_preflight(pid, task_prompt)

        brief_out = self.build_synthesis_brief(pid, task_prompt, preflight_result=preflight_out)
        verify_out = self.run_verification(pid, target_path, output_dir)

        pf_w = float(eff_grid.get_int("preflight_weight_percent"))
        vf_w = float(eff_grid.get_int("verification_weight_percent"))
        scale = float(eff_grid.get_int("analog_scale_max"))
        pf_score = float(preflight_out["preflight"]["preflight_score"])
        vf_score = float(verify_out["verification_score"])
        overall = int(round((pf_score * pf_w + vf_score * vf_w) / scale)) if not skip_preflight else int(vf_score)

        wb_result: dict[str, Any] = {"published": False, "reason": "no_candidate_provided"}
        if writeback_candidate:
            pub = WritebackPublisher(eff_grid)
            wb_result = pub.publish_candidate(
                writeback_candidate,
                is_private_workspace_data=False,
                execute_live=execute_live_writeback,
            )

        receipt = {
            "schema_id": "universal.domain_harness_receipt.v1",
            "profile_id": pid,
            "alias": pcfg.get("alias", ""),
            "display_name": pcfg.get("display_name", pid),
            "task": task_prompt,
            "target": str(target_path),
            "timestamp_utc": utc_now_iso(),
            "overall_confidence": overall,
            "usable_floor": eff_grid.get_int("usable_confidence_floor"),
            "passed": bool(verify_out["passed"]) and overall >= eff_grid.get_int("usable_confidence_floor"),
            "preflight": preflight_out["preflight"],
            "verification": verify_out,
            "writeback": wb_result,
        }
        receipt_path = output_dir / f"{pcfg.get('alias', pid)}_receipt.json"
        brief_path = output_dir / f"{pcfg.get('alias', pid)}_brief.md"
        receipt_path.write_text(json.dumps(receipt, indent=1) + "\n", encoding="utf-8")
        brief_path.write_text(brief_out["brief_markdown"], encoding="utf-8")
        receipt["receipt_path"] = str(receipt_path)
        receipt["brief_path"] = str(brief_path)
        return receipt
