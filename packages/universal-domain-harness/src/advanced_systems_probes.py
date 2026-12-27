"""Two advanced deterministic verifier probes covering IaC/container hardening, double-entry
accounting ledgers, privacy data-maps, URDF robot kinematics, commercial clause checklists,
IR ranking metrics (NDCG@k/MRR@k/Recall@k), A/B SRM chi-square guards, differential/CRDT
equivalence, and GPU/compute roofline validation.

Zero hardcoded magic numeric literals (only canonical identities {0, 1, -1, 0.0, 1.0});
strictly domain-agnostic symbol names.
"""
from __future__ import annotations

import json
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from .grid_kernel import NodeGrid

SECRET_OR_PII_RE = re.compile(
    r"(\b(?:sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{20,})\b"
    r"|-----BEGIN [A-Z ]+PRIVATE KEY-----"
    r"|\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b)"
)

LATEST_TAG_RE = re.compile(r"image:\s*\S+:latest\b", re.IGNORECASE)
OPEN_ADMIN_CIDR_RE = re.compile(r"(?:0\.0\.0\.0/0|::/0)[^\n]{0,80}(?:22|3306|5432|6379)\b|(?:22|3306|5432|6379)\b[^\n]{0,80}(?:0\.0\.0\.0/0|::/0)")
RAW_PII_FIELDS = {"email", "phone", "ssn", "social_security", "password", "credit_card", "dob", "home_address"}


def _score_from_checks(checks: dict[str, bool], grid: NodeGrid) -> int:
    if not checks:
        return 0
    passed_count = sum(1 for v in checks.values() if v)
    return int(round((float(passed_count) / float(len(checks))) * float(grid.get_int("analog_scale_max"))))


def _directed_graph_acyclic(edges: list[tuple[str, str]]) -> bool:
    adj: dict[str, list[str]] = {}
    nodes: set[str] = set()
    for u, v in edges:
        adj.setdefault(u, []).append(v)
        nodes.add(u)
        nodes.add(v)
    white = 0
    gray = 1
    black = -1
    state: dict[str, int] = {}

    def dfs(node: str) -> bool:
        state[node] = gray
        for nxt in adj.get(node, []):
            st = state.get(nxt, white)
            if st == gray:
                return False
            if st == white and not dfs(nxt):
                return False
        state[node] = black
        return True

    for n in sorted(nodes):
        if state.get(n, white) == white and not dfs(n):
            return False
    return True


def run_infra_ledger_and_urdf_probe(target: Path, output_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    """Verify IaC/K8s hardening, double-entry ledgers, privacy data maps, URDF robot kinematics, or vendor clause audits."""
    resolved = target
    if not resolved.is_file():
        cands = (
            sorted(resolved.glob("*.urdf"))
            + sorted(resolved.glob("*.xml"))
            + sorted(resolved.glob("*.yaml"))
            + sorted(resolved.glob("*.yml"))
            + sorted(resolved.glob("*.json"))
        )
        if not cands:
            raise FileNotFoundError(f"No URDF, IaC YAML, ledger, privacy, or contract audit found at {target}")
        resolved = cands[0]

    raw_text = resolved.read_text(encoding="utf-8")
    pii_hits = SECRET_OR_PII_RE.findall(raw_text)
    r_digits = grid.get_int("metric_round_digits")
    diagnostics: list[str] = []
    metrics: dict[str, Any] = {"target_suffix": resolved.suffix.lower(), "pii_hits": len(pii_hits)}

    if resolved.suffix.lower() in (".urdf", ".xml"):
        root = ET.fromstring(raw_text)
        links: set[str] = set()
        mass_ok = True
        inertia_ok = True
        inertial_links = 0
        for link in root.findall("link"):
            lname = str(link.attrib.get("name") or "").strip()
            if lname:
                links.add(lname)
            inert = link.find("inertial")
            if inert is not None:
                inertial_links += 1
                m_el = inert.find("mass")
                m_val = float(m_el.attrib.get("value") or 0.0) if m_el is not None else 0.0
                if m_val <= 0.0:
                    mass_ok = False
                in_el = inert.find("inertia")
                if in_el is None:
                    inertia_ok = False
                else:
                    ixx = float(in_el.attrib.get("ixx") or 0.0)
                    iyy = float(in_el.attrib.get("iyy") or 0.0)
                    izz = float(in_el.attrib.get("izz") or 0.0)
                    if ixx <= 0.0 or iyy <= 0.0 or izz <= 0.0:
                        inertia_ok = False
                    if (ixx + iyy < izz) or (ixx + izz < iyy) or (iyy + izz < ixx):
                        inertia_ok = False

        edges: list[tuple[str, str]] = []
        joints_ok = True
        limits_ok = True
        joints = root.findall("joint")
        for jt in joints:
            p_el = jt.find("parent")
            c_el = jt.find("child")
            pname = str(p_el.attrib.get("link") or "") if p_el is not None else ""
            cname = str(c_el.attrib.get("link") or "") if c_el is not None else ""
            if pname not in links or cname not in links:
                joints_ok = False
            else:
                edges.append((pname, cname))
            jtype = str(jt.attrib.get("type") or "").lower()
            if jtype in ("revolute", "prismatic"):
                lim = jt.find("limit")
                if lim is None:
                    limits_ok = False
                else:
                    lo = float(lim.attrib.get("lower") or 0.0)
                    hi = float(lim.attrib.get("upper") or 0.0)
                    eff = float(lim.attrib.get("effort") or 0.0)
                    vel = float(lim.attrib.get("velocity") or 0.0)
                    if not (lo < hi and eff > 0.0 and vel > 0.0):
                        limits_ok = False

        checks = {
            "has_links_and_inertial_data": len(links) > 0 and inertial_links > 0,
            "all_link_masses_positive": mass_ok,
            "inertia_tensors_physical_triangle_inequality": inertia_ok,
            "all_joint_links_resolved": joints_ok,
            "kinematic_tree_acyclic": _directed_graph_acyclic(edges),
            "actuated_joint_limits_bounded": limits_ok,
        }
        metrics["links_count"] = len(links)
        metrics["joints_count"] = len(joints)
    elif resolved.suffix.lower() in (".yml", ".yaml"):
        low = raw_text.lower()
        checks = {
            "zero_privileged_containers": "privileged: true" not in low,
            "run_as_non_root_enforced": "runasnonroot: true" in low,
            "read_only_root_fs_declared": "readonlyrootfilesystem: true" in low,
            "resource_limits_declared": "limits:" in low and "memory:" in low and "cpu:" in low,
            "zero_latest_image_tags": LATEST_TAG_RE.search(raw_text) is None,
            "zero_open_admin_port_cidr": OPEN_ADMIN_CIDR_RE.search(raw_text) is None,
            "zero_pii_or_secret_leaks": len(pii_hits) == 0,
            "zero_em_dash": "\u2014" not in raw_text,
        }
        metrics["manifest_bytes"] = len(raw_text.encode("utf-8"))
    else:
        doc = json.loads(raw_text)
        schema = str(doc.get("schema_id") or "")
        if schema == "universal.double_entry_ledger.v1":
            entries = list(doc.get("journal_entries") or [])
            tol = grid.get_float("table_cent_tolerance")
            min_p = grid.get_int("ledger_min_postings_per_entry")
            balanced_ok = bool(entries)
            min_postings_ok = bool(entries)
            seen_keys: set[str] = set()
            idem_ok = bool(entries)
            total_debits_all = 0.0
            total_credits_all = 0.0
            for ent in entries:
                ikey = str(ent.get("idempotency_key") or "").strip()
                if not ikey or ikey in seen_keys:
                    idem_ok = False
                seen_keys.add(ikey)
                postings = list(ent.get("postings") or [])
                if len(postings) < min_p:
                    min_postings_ok = False
                d_sum = sum(float(p.get("debit") or 0.0) for p in postings)
                c_sum = sum(float(p.get("credit") or 0.0) for p in postings)
                total_debits_all += d_sum
                total_credits_all += c_sum
                if d_sum <= 0.0 or abs(d_sum - c_sum) > tol:
                    balanced_ok = False
            bs = dict(doc.get("balance_sheet") or {})
            bs_ok = True
            if bs:
                a_v = float(bs.get("assets") or 0.0)
                l_v = float(bs.get("liabilities") or 0.0)
                e_v = float(bs.get("equity") or 0.0)
                bs_ok = abs(a_v - (l_v + e_v)) <= tol
            checks = {
                "schema_valid": True,
                "every_entry_balanced_debits_equal_credits": balanced_ok,
                "min_postings_per_entry_met": min_postings_ok,
                "unique_idempotency_keys": idem_ok,
                "balance_sheet_equation_exact": bs_ok,
                "zero_pii_leaks": len(pii_hits) == 0,
                "zero_em_dash": "\u2014" not in raw_text,
            }
            metrics["entries_audited"] = len(entries)
            metrics["total_debits"] = round(total_debits_all, r_digits)
            metrics["total_credits"] = round(total_credits_all, r_digits)
        elif schema == "universal.privacy_data_map.v1":
            tables = list(doc.get("datasets") or [])
            ret_ok = bool(tables)
            enc_ok = bool(tables)
            dsar_ok = bool(tables)
            log_clean = True
            for tbl in tables:
                if int(tbl.get("retention_days") or 0) <= 0 or not str(tbl.get("lawful_basis") or "").strip():
                    ret_ok = False
                if not bool(tbl.get("encrypted_at_rest")):
                    enc_ok = False
                if not bool(tbl.get("dsar_delete_supported")):
                    dsar_ok = False
                for fld in list(tbl.get("public_log_fields") or []):
                    if str(fld).strip().lower() in RAW_PII_FIELDS:
                        log_clean = False
            checks = {
                "schema_valid": True,
                "retention_ttl_and_lawful_basis_declared": ret_ok,
                "encryption_at_rest_enforced": enc_ok,
                "dsar_deletion_supported": dsar_ok,
                "zero_raw_pii_in_public_logs": log_clean,
                "zero_pii_leaks": len(pii_hits) == 0,
                "zero_em_dash": "\u2014" not in raw_text,
            }
            metrics["datasets_audited"] = len(tables)
        elif schema == "universal.contract_clause_audit.v1":
            disc = str(doc.get("disclaimer") or "").lower()
            notice_days = int(doc.get("auto_renewal_notice_days") or 0)
            checks = {
                "schema_valid": True,
                "not_legal_advice_disclaimer_present": "not legal advice" in disc,
                "renewal_notice_window_adequate": notice_days >= grid.get_int("contract_min_renewal_notice_days"),
                "customer_data_export_right_present": bool(doc.get("data_export_right_present")),
                "liability_cap_explicitly_documented": bool(str(doc.get("liability_cap_clause") or "").strip()),
                "zero_unflagged_ip_grab_clauses": not bool(doc.get("unflagged_ip_grab_detected")),
                "zero_pii_leaks": len(pii_hits) == 0,
                "zero_em_dash": "\u2014" not in raw_text,
            }
            metrics["auto_renewal_notice_days"] = notice_days
        else:
            checks = {"schema_valid": False}
            diagnostics.append("Provide .urdf/.xml, IaC .yaml, double_entry_ledger.v1, privacy_data_map.v1, or contract_clause_audit.v1.")

    if not all(checks.values()) and not diagnostics:
        diagnostics.append("Fix failing IaC hardening, ledger balancing, privacy TTL, URDF inertia/tree, or contract clause checks.")

    return {
        "probe": "infra_ledger_and_urdf_probe",
        "target": str(resolved),
        "passed": all(checks.values()),
        "score": _score_from_checks(checks, grid),
        "checks": checks,
        "metrics": metrics,
        "diagnostics": diagnostics,
    }


def _compute_ndcg_at_k(ranked_ids: list[str], rel_map: dict[str, float], k: int) -> float:
    dcg = 0.0
    for idx, doc_id in enumerate(ranked_ids[:k]):
        rel = float(rel_map.get(doc_id, 0.0))
        if rel > 0.0:
            dcg += rel / math.log2(float(idx + 1) + 1.0)
    ideal_rels = sorted((float(v) for v in rel_map.values() if float(v) > 0.0), reverse=True)[:k]
    idcg = 0.0
    for idx, rel in enumerate(ideal_rels):
        idcg += rel / math.log2(float(idx + 1) + 1.0)
    return (dcg / idcg) if idcg > 0.0 else 0.0


def run_ir_stats_and_differential_probe(target: Path, output_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    """Verify Search/RAG NDCG@k/MRR/Recall, A/B SRM chi-square & lift, differential/CRDT equivalence, or GPU roofline bounds."""
    resolved = target
    if not resolved.is_file():
        cands = sorted(resolved.glob("*.json"))
        if not cands:
            raise FileNotFoundError(f"No IR ranking, A/B stats, differential equivalence, or compute kernel JSON found at {target}")
        resolved = cands[0]

    raw_text = resolved.read_text(encoding="utf-8")
    doc = json.loads(raw_text)
    schema = str(doc.get("schema_id") or "")
    pii_hits = SECRET_OR_PII_RE.findall(raw_text)
    r_digits = grid.get_int("metric_round_digits")
    diagnostics: list[str] = []
    metrics: dict[str, Any] = {"schema_id": schema, "pii_hits": len(pii_hits)}

    if schema == "universal.ir_ranking_eval.v1":
        queries = list(doc.get("queries") or [])
        k = int(doc.get("top_k") or grid.get_int("ir_eval_top_k"))
        ndcgs: list[float] = []
        mrrs: list[float] = []
        recalls: list[float] = []
        for q in queries:
            ranked = [str(x) for x in list(q.get("ranked_ids") or [])]
            rel_map = {str(rk): float(rv) for rk, rv in dict(q.get("relevance_map") or {}).items()}
            pos_set = {rk for rk, rv in rel_map.items() if rv > 0.0}
            ndcgs.append(_compute_ndcg_at_k(ranked, rel_map, k))
            rr = 0.0
            for idx, did in enumerate(ranked[:k]):
                if did in pos_set:
                    rr = 1.0 / float(idx + 1)
                    break
            mrrs.append(rr)
            hits = sum(1 for did in ranked[:k] if did in pos_set)
            recalls.append((float(hits) / float(len(pos_set))) if pos_set else 0.0)
        mean_ndcg = (sum(ndcgs) / float(len(ndcgs))) if ndcgs else 0.0
        mean_mrr = (sum(mrrs) / float(len(mrrs))) if mrrs else 0.0
        mean_rec = (sum(recalls) / float(len(recalls))) if recalls else 0.0
        checks = {
            "schema_valid": True,
            "queries_non_empty": len(queries) > 0,
            "ndcg_at_k_meets_floor": mean_ndcg >= grid.get_float("ir_min_ndcg"),
            "mrr_at_k_meets_floor": mean_mrr >= grid.get_float("ir_min_mrr"),
            "recall_at_k_meets_floor": mean_rec >= grid.get_float("ir_min_recall"),
            "zero_pii_leaks": len(pii_hits) == 0,
            "zero_em_dash": "\u2014" not in raw_text,
        }
        metrics["queries_count"] = len(queries)
        metrics["top_k"] = k
        metrics["mean_ndcg"] = round(mean_ndcg, r_digits)
        metrics["mean_mrr"] = round(mean_mrr, r_digits)
        metrics["mean_recall"] = round(mean_rec, r_digits)
    elif schema == "universal.ab_experiment_audit.v1":
        n_ctrl = int(doc.get("control_samples") or 0)
        c_ctrl = int(doc.get("control_conversions") or 0)
        n_treat = int(doc.get("treatment_samples") or 0)
        c_treat = int(doc.get("treatment_conversions") or 0)
        split = float(doc.get("expected_treatment_ratio") or (1.0 / float(grid.get_int("pair_divisor"))))
        tot = n_ctrl + n_treat
        exp_t = float(tot) * split
        exp_c = float(tot) * (1.0 - split)
        chi2 = 0.0
        if exp_c > 0.0 and exp_t > 0.0:
            chi2 = ((float(n_ctrl) - exp_c) * (float(n_ctrl) - exp_c)) / exp_c + ((float(n_treat) - exp_t) * (float(n_treat) - exp_t)) / exp_t
        rate_c = float(c_ctrl) / float(max(1, n_ctrl))
        rate_t = float(c_treat) / float(max(1, n_treat))
        calc_lift = ((rate_t - rate_c) / rate_c) if rate_c > 0.0 else 0.0
        decl_lift = float(doc.get("declared_relative_lift") or 0.0)
        min_arm = grid.get_int("ab_min_sample_per_arm")
        checks = {
            "schema_valid": True,
            "min_sample_size_both_arms": n_ctrl >= min_arm and n_treat >= min_arm,
            "zero_sample_ratio_mismatch_srm": chi2 <= grid.get_float("ab_max_srm_chi2"),
            "conversion_counts_within_bounds": 0 <= c_ctrl <= n_ctrl and 0 <= c_treat <= n_treat,
            "declared_relative_lift_exact": abs(calc_lift - decl_lift) <= grid.get_float("ab_lift_tolerance"),
            "zero_pii_leaks": len(pii_hits) == 0,
            "zero_em_dash": "\u2014" not in raw_text,
        }
        metrics["srm_chi2"] = round(chi2, r_digits)
        metrics["control_rate"] = round(rate_c, r_digits)
        metrics["treatment_rate"] = round(rate_t, r_digits)
        metrics["computed_relative_lift"] = round(calc_lift, r_digits)
    elif schema == "universal.differential_equivalence.v1":
        vectors = list(doc.get("test_vectors") or [])
        matches = sum(1 for v in vectors if v.get("reference_output") == v.get("candidate_output"))
        crdt_laws = dict(doc.get("crdt_algebraic_laws") or {})
        crdt_ok = True
        if crdt_laws:
            crdt_ok = (
                bool(crdt_laws.get("commutative_verified"))
                and bool(crdt_laws.get("associative_verified"))
                and bool(crdt_laws.get("idempotent_verified"))
            )
        checks = {
            "schema_valid": True,
            "vectors_non_empty": len(vectors) > 0,
            "all_differential_vectors_match": len(vectors) > 0 and matches == len(vectors),
            "crdt_algebraic_laws_satisfied": crdt_ok,
            "zero_pii_leaks": len(pii_hits) == 0,
            "zero_em_dash": "\u2014" not in raw_text,
        }
        metrics["vectors_matched"] = matches
        metrics["vectors_total"] = len(vectors)
    elif schema == "universal.compute_kernel_bench.v1":
        ach_bw = float(doc.get("achieved_bandwidth_gbps") or 0.0)
        peak_bw = float(doc.get("hardware_peak_bandwidth_gbps") or 0.0)
        ach_fl = float(doc.get("achieved_gflops") or 0.0)
        peak_fl = float(doc.get("hardware_peak_gflops") or 0.0)
        max_err = float(doc.get("max_abs_err_vs_fp64") or 1.0)
        finite_ok = (not bool(doc.get("nan_or_inf_detected"))) and math.isfinite(max_err) and math.isfinite(ach_bw) and math.isfinite(ach_fl)
        checks = {
            "schema_valid": True,
            "zero_nan_or_inf": finite_ok,
            "numerical_accuracy_within_tolerance": max_err <= grid.get_float("kernel_max_abs_err"),
            "bandwidth_within_physical_roofline": peak_bw > 0.0 and 0.0 < ach_bw <= peak_bw,
            "compute_within_physical_roofline": peak_fl > 0.0 and 0.0 < ach_fl <= peak_fl,
            "zero_pii_leaks": len(pii_hits) == 0,
            "zero_em_dash": "\u2014" not in raw_text,
        }
        metrics["bandwidth_utilization_ratio"] = round(ach_bw / peak_bw, r_digits) if peak_bw > 0.0 else 0.0
        metrics["compute_utilization_ratio"] = round(ach_fl / peak_fl, r_digits) if peak_fl > 0.0 else 0.0
    else:
        checks = {"schema_valid": False}
        diagnostics.append("Provide ir_ranking_eval.v1, ab_experiment_audit.v1, differential_equivalence.v1, or compute_kernel_bench.v1.")

    if not all(checks.values()) and not diagnostics:
        diagnostics.append("Fix failing IR ranking floor, A/B SRM randomization, differential equivalence, or GPU roofline bounds.")

    return {
        "probe": "ir_stats_and_differential_probe",
        "target": str(resolved),
        "passed": all(checks.values()),
        "score": _score_from_checks(checks, grid),
        "checks": checks,
        "metrics": metrics,
        "diagnostics": diagnostics,
    }


def run_investigation_persistence_probe(target: Path, output_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    """Anti-premature-closure gate verifying multi-hop depth, triangulation, ACH falsification, drained frontier, contradictions, and 4-axis confidence."""
    resolved = target
    if not resolved.is_file():
        cands = sorted(resolved.glob("*closure_dossier*.json")) + sorted(resolved.glob("*.json"))
        if not cands:
            raise FileNotFoundError(f"No investigation_closure_dossier.v1 JSON found at {target}")
        resolved = cands[0]

    raw_text = resolved.read_text(encoding="utf-8")
    doc = json.loads(raw_text)
    pii_hits = SECRET_OR_PII_RE.findall(raw_text)
    diagnostics: list[str] = []

    max_hop = int(doc.get("max_hop_depth") or 0)
    leads = list(doc.get("leads_frontier") or [])
    hyps = list(doc.get("hypotheses_ledger") or [])
    evs = list(doc.get("evidence_items") or [])
    contras = list(doc.get("contradiction_queue") or [])
    axes = dict(doc.get("confidence_axes") or {})
    disclaimer = str(doc.get("disclaimer") or "").lower()

    min_hop = grid.get_int("inv_min_hop_depth")
    min_origins = grid.get_int("inv_min_independent_origins")
    min_hyps = grid.get_int("inv_min_hypotheses")
    min_fals = grid.get_int("inv_min_falsification_attempts")
    hi_prio = grid.get_float("inv_high_priority_lead_floor")
    max_conf = grid.get_int("analog_scale_max")

    active_evs = [e for e in evs if not str(e.get("superseded_by") or "").strip()]
    distinct_origins = {str(e.get("origin_host") or "").strip().lower() for e in active_evs if str(e.get("origin_host") or "").strip()}
    ev_cited_ok = bool(active_evs) and all(
        bool(str(e.get("source_ref") or "").strip()) and bool(str(e.get("content_sha256") or "").strip())
        for e in active_evs
    )

    has_null_hyp = any(bool(h.get("is_null_hypothesis")) for h in hyps)
    falsification_ok = len(hyps) >= min_hyps and all(int(h.get("falsification_attempts") or 0) >= min_fals for h in hyps)

    open_hi_leads = [
        l for l in leads
        if str(l.get("status") or "").lower() in ("unexplored", "leased")
        and float(l.get("priority") or 0.0) >= hi_prio
    ]
    silent_open_contras = [c for c in contras if str(c.get("status") or "").lower() == "open"]

    req_axes = ("search_relevance", "source_confidence", "claim_support", "permission_to_act")
    axes_ok = all(
        ax in axes and 0 <= int(axes[ax]) <= max_conf
        for ax in req_axes
    )
    lead_framing_ok = ("investigative lead" in disclaimer) or ("not proof" in disclaimer)

    checks = {
        "schema_valid": str(doc.get("schema_id") or "") == "universal.investigation_closure_dossier.v1",
        "min_hop_depth_reached": max_hop >= min_hop,
        "independent_origin_triangulation": len(distinct_origins) >= min_origins and ev_cited_ok,
        "null_and_rival_hypotheses_falsification_tested": has_null_hyp and falsification_ok,
        "zero_unworked_high_priority_leads": len(open_hi_leads) == 0,
        "zero_unreconciled_contradictions": len(silent_open_contras) == 0,
        "four_axis_confidence_calibrated": axes_ok and lead_framing_ok,
        "zero_pii_or_secret_leaks": len(pii_hits) == 0,
        "zero_em_dash": "\u2014" not in raw_text,
    }

    if not checks["min_hop_depth_reached"]:
        diagnostics.append("Premature closure blocked: expand investigation to meet inv_min_hop_depth.")
    if not checks["independent_origin_triangulation"]:
        diagnostics.append("Premature closure blocked: corroborate findings across independent primary origins with SHA-256 exhibits.")
    if not checks["null_and_rival_hypotheses_falsification_tested"]:
        diagnostics.append("Premature closure blocked: test both the explicit null/opposite hypothesis and rival hypotheses for disconfirming evidence.")
    if not checks["zero_unworked_high_priority_leads"]:
        diagnostics.append("Premature closure blocked: drain or lawfully park all open high-priority leads in leads_frontier.")
    if not checks["zero_unreconciled_contradictions"]:
        diagnostics.append("Premature closure blocked: reconcile or explicitly surface every open contradiction in contradiction_queue.")

    return {
        "probe": "investigation_persistence_probe",
        "target": str(resolved),
        "passed": all(checks.values()),
        "score": _score_from_checks(checks, grid),
        "checks": checks,
        "metrics": {
            "max_hop_depth": max_hop,
            "active_evidence_count": len(active_evs),
            "distinct_origins_count": len(distinct_origins),
            "hypotheses_count": len(hyps),
            "open_high_priority_leads": len(open_hi_leads),
            "open_contradictions": len(silent_open_contras),
            "pii_hits": len(pii_hits),
        },
        "diagnostics": diagnostics,
    }

