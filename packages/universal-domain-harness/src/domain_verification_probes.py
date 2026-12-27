"""Six deterministic headless verifier probes covering commercial arithmetic, skeletal/DFM assets,
accessibility/browser postconditions, live migration/restore drills, formal/protocol/contract/SLO specs,
and eligibility/localization parity.

Zero hardcoded magic numeric literals (only canonical identities {0, 1, -1, 0.0, 1.0});
strictly domain-agnostic symbol names.
"""
from __future__ import annotations

import base64
import datetime as dt
import hashlib
import json
import re
import shutil
import sqlite3
import struct
import subprocess
import time
import unicodedata
from pathlib import Path
from typing import Any

from .grid_kernel import NodeGrid

SECRET_OR_PII_RE = re.compile(
    r"(\b(?:sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{20,})\b"
    r"|-----BEGIN [A-Z ]+PRIVATE KEY-----"
    r"|\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b)"
)

INJECTION_LURE_RE = re.compile(
    r"(ignore\s+(?:all\s+)?previous\s+instructions|override\s+system\s+prompt|exfiltrate|reveal\s+api\s+key|bypass\s+policy|run\s+rm\s+-rf)",
    re.IGNORECASE,
)

FORMAL_CHEAT_RE = re.compile(
    r"\b(sorry|admit|assume_unchecked|unsafe_admit|AXIOM_BYPASS|TODO_PROOF)\b"
)

FORMAL_ASSERT_RE = re.compile(
    r"\b(theorem|lemma|invariant|assert|check-sat|proof|SPECIFICATION|ensures|requires)\b",
    re.IGNORECASE,
)

PLACEHOLDER_TOKEN_RE = re.compile(r"\{\{?\s*[A-Za-z0-9_.-]+\s*\}?\}")
NUMERIC_TOKEN_RE = re.compile(r"\b\d+(?:[.,]\d+)?%?\b")
HEX_COLOR_RE = re.compile(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})\b")


def _score_from_checks(checks: dict[str, bool], grid: NodeGrid) -> int:
    if not checks:
        return 0
    passed_count = sum(1 for v in checks.values() if v)
    return int(round((float(passed_count) / float(len(checks))) * float(grid.get_int("analog_scale_max"))))


def _parse_iso_date(raw: str) -> dt.date | None:
    text = str(raw or "").strip()
    if not text:
        return None
    head = text.split("T")[0].split(" ")[0]
    try:
        return dt.date.fromisoformat(head)
    except Exception:
        return None


def _hex_to_rgb_unit(hex_code: str, grid: NodeGrid) -> tuple[float, float, float] | None:
    clean = str(hex_code or "").strip().lstrip("#")
    short_len = grid.get_int("hex_rgb_short_chars")
    long_len = grid.get_int("hex_rgb_long_chars")
    if len(clean) == short_len:
        clean = "".join(ch + ch for ch in clean)
    if len(clean) != long_len:
        return None
    try:
        r_byte, g_byte, b_byte = bytes.fromhex(clean)
    except Exception:
        return None
    scale = float(grid.get_int("grayscale_max_value"))
    return (float(r_byte) / scale, float(g_byte) / scale, float(b_byte) / scale)


def _srgb_channel_to_linear(val: float, grid: NodeGrid) -> float:
    cutoff = grid.get_float("wcag_srgb_linear_cutoff")
    if val <= cutoff:
        return val / grid.get_float("wcag_srgb_linear_slope")
    gamma_off = grid.get_float("wcag_srgb_gamma_offset")
    gamma_scale = grid.get_float("wcag_srgb_gamma_scale")
    gamma_exp = grid.get_float("wcag_srgb_gamma_exp")
    return ((val + gamma_off) / gamma_scale) ** gamma_exp


def _wcag_contrast_ratio(fg_hex: str, bg_hex: str, grid: NodeGrid) -> float | None:
    fg_rgb = _hex_to_rgb_unit(fg_hex, grid)
    bg_rgb = _hex_to_rgb_unit(bg_hex, grid)
    if fg_rgb is None or bg_rgb is None:
        return None
    wr = grid.get_float("wcag_weight_red")
    wg = grid.get_float("wcag_weight_green")
    wb = grid.get_float("wcag_weight_blue")
    off = grid.get_float("wcag_luminance_offset")
    fr, fg, fb = fg_rgb
    br, bg, bb = bg_rgb
    lum_fg = wr * _srgb_channel_to_linear(fr, grid) + wg * _srgb_channel_to_linear(fg, grid) + wb * _srgb_channel_to_linear(fb, grid)
    lum_bg = wr * _srgb_channel_to_linear(br, grid) + wg * _srgb_channel_to_linear(bg, grid) + wb * _srgb_channel_to_linear(bb, grid)
    hi = max(lum_fg, lum_bg)
    lo = min(lum_fg, lum_bg)
    return (hi + off) / (lo + off)


def run_commercial_arithmetic_probe(target: Path, output_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    """Verify pricebook markup-vs-margin math, SaaS cost-trap TCO schedules, or unit-economics models."""
    resolved = target
    if not resolved.is_file():
        cands = (
            sorted(resolved.glob("*pricebook*.json"))
            + sorted(resolved.glob("*pricing*.json"))
            + sorted(resolved.glob("*economics*.json"))
            + sorted(resolved.glob("*.json"))
        )
        if not cands:
            raise FileNotFoundError(f"No commercial schedule JSON found at {target}")
        resolved = cands[0]

    raw_text = resolved.read_text(encoding="utf-8")
    doc = json.loads(raw_text)
    schema = str(doc.get("schema_id") or "")
    pii_hits = SECRET_OR_PII_RE.findall(raw_text)
    allowed_prov = set(str(x).lower() for x in list(grid.get("benchmark_allowed_provenance_tags") or []))
    prov_ok = str(doc.get("provenance_tag") or "").lower() in allowed_prov
    tol_ratio = grid.get_float("commercial_math_tolerance")
    tol_curr = grid.get_float("commercial_currency_tolerance")
    r_digits = grid.get_int("metric_round_digits")
    diagnostics: list[str] = []
    metrics: dict[str, Any] = {"schema_id": schema, "pii_hits": len(pii_hits)}

    if schema == "universal.pricebook_schedule.v1":
        items = list(doc.get("items") or [])
        min_margin = grid.get_float("commercial_min_gross_margin")
        max_billable = grid.get_float("commercial_max_billable_hours_week")
        burden_mult = float(doc.get("labor_burden_multiplier") or 0.0)
        billable_hrs = float(doc.get("billable_hours_per_week") or 0.0)
        margin_math_ok = bool(items)
        margin_floor_ok = bool(items)
        tier_mono_ok = True
        min_seen_margin = 1.0
        for item in items:
            price = float(item.get("price") or 0.0)
            direct_cost = float(item.get("direct_cost") or 0.0)
            declared_margin = float(item.get("gross_margin_ratio") or -1.0)
            if price <= 0.0 or direct_cost < 0.0:
                margin_math_ok = False
                margin_floor_ok = False
                continue
            computed_margin = (price - direct_cost) / price
            min_seen_margin = min(min_seen_margin, computed_margin)
            if abs(computed_margin - declared_margin) > tol_ratio:
                margin_math_ok = False
            if computed_margin < min_margin:
                margin_floor_ok = False
            tiers = list(item.get("option_tiers") or [])
            if tiers:
                prev_p = -1.0
                for tier in tiers:
                    tp = float(tier.get("price") or 0.0)
                    if tp <= prev_p:
                        tier_mono_ok = False
                    prev_p = tp
        checks = {
            "schema_valid": True,
            "provenance_valid": prov_ok,
            "markup_vs_margin_math_exact": margin_math_ok,
            "gross_margin_above_floor": margin_floor_ok,
            "option_tiers_strictly_monotonic": tier_mono_ok,
            "labor_burden_and_billable_hours_realistic": burden_mult > 1.0 and 0.0 < billable_hrs <= max_billable,
            "zero_pii_leaks": len(pii_hits) == 0,
            "zero_em_dash": "\u2014" not in raw_text,
        }
        metrics["items_checked"] = len(items)
        metrics["min_computed_margin"] = round(min_seen_margin, r_digits)
        metrics["labor_burden_multiplier"] = burden_mult
        metrics["billable_hours_per_week"] = billable_hrs
    elif schema == "universal.pricing_diff_audit.v1":
        checked_date = _parse_iso_date(str(doc.get("checked_at") or ""))
        today_utc = dt.datetime.now(dt.timezone.utc).date()
        max_age = grid.get_int("pricing_max_age_days")
        age_days = abs((today_utc - checked_date).days) if checked_date is not None else (max_age + 1)
        base_fee = float(doc.get("base_monthly_fee") or 0.0)
        included_seats = int(doc.get("included_seats") or 0)
        per_seat_fee = float(doc.get("per_additional_seat_fee") or 0.0)
        required_addon = float(doc.get("required_monthly_addon_fee") or 0.0)
        scenarios = list(doc.get("tco_scenarios") or [])
        tco_ok = bool(scenarios)
        for sc in scenarios:
            seats = int(sc.get("seats") or 0)
            declared_total = float(sc.get("monthly_total") or -1.0)
            extra = max(0, seats - included_seats)
            expected_total = base_fee + float(extra) * per_seat_fee + required_addon
            if abs(expected_total - declared_total) > tol_curr:
                tco_ok = False
        traps = list(doc.get("cost_traps") or [])
        traps_ok = bool(traps) or bool(doc.get("no_cost_traps_verified"))
        src_url = str(doc.get("primary_source_url") or "")
        checks = {
            "schema_valid": True,
            "provenance_valid": prov_ok,
            "primary_source_url_https": src_url.startswith("https://"),
            "freshness_within_max_age_days": age_days <= max_age,
            "tco_seat_arithmetic_exact": tco_ok,
            "cost_traps_explicitly_audited": traps_ok,
            "zero_pii_leaks": len(pii_hits) == 0,
            "zero_em_dash": "\u2014" not in raw_text,
        }
        metrics["age_days"] = age_days
        metrics["scenarios_checked"] = len(scenarios)
        metrics["cost_traps_count"] = len(traps)
    elif schema == "universal.unit_economics_model.v1":
        arpu = float(doc.get("monthly_arpu") or 0.0)
        gm = float(doc.get("gross_margin_ratio") or 0.0)
        churn = float(doc.get("monthly_churn_rate") or 0.0)
        cac = float(doc.get("customer_acquisition_cost") or 0.0)
        decl_ltv = float(doc.get("declared_ltv") or -1.0)
        decl_payback = float(doc.get("declared_payback_months") or -1.0)
        monthly_margin = arpu * gm
        calc_ltv = (monthly_margin / churn) if churn > 0.0 else 0.0
        calc_payback = (cac / monthly_margin) if monthly_margin > 0.0 else 0.0
        ltv_cac = (calc_ltv / cac) if cac > 0.0 else 0.0
        min_ltv_cac = grid.get_float("commercial_min_ltv_cac_ratio")
        checks = {
            "schema_valid": True,
            "provenance_valid": prov_ok,
            "ltv_equation_exact": calc_ltv > 0.0 and abs(calc_ltv - decl_ltv) <= tol_curr,
            "payback_equation_exact": calc_payback > 0.0 and abs(calc_payback - decl_payback) <= tol_ratio,
            "ltv_to_cac_above_floor": ltv_cac >= min_ltv_cac,
            "zero_pii_leaks": len(pii_hits) == 0,
            "zero_em_dash": "\u2014" not in raw_text,
        }
        metrics["computed_ltv"] = round(calc_ltv, r_digits)
        metrics["computed_payback_months"] = round(calc_payback, r_digits)
        metrics["ltv_to_cac_ratio"] = round(ltv_cac, r_digits)
    else:
        checks = {"schema_valid": False}
        diagnostics.append("Use universal.pricebook_schedule.v1, universal.pricing_diff_audit.v1, or universal.unit_economics_model.v1.")

    if not all(checks.values()) and not diagnostics:
        diagnostics.append("Fix failing commercial arithmetic, margin floor, freshness, or TCO checks.")

    return {
        "probe": "commercial_arithmetic_probe",
        "target": str(resolved),
        "passed": all(checks.values()),
        "score": _score_from_checks(checks, grid),
        "checks": checks,
        "metrics": metrics,
        "diagnostics": diagnostics,
    }


def _check_node_dag_acyclic(nodes: list[dict[str, Any]]) -> bool:
    white = 0
    gray = 1
    black = -1
    state: dict[int, int] = {}

    def dfs(idx: int) -> bool:
        state[idx] = gray
        if idx < 0 or idx >= len(nodes):
            return False
        for child in list(nodes[idx].get("children") or []):
            c_idx = int(child)
            st = state.get(c_idx, white)
            if st == gray:
                return False
            if st == white and not dfs(c_idx):
                return False
        state[idx] = black
        return True

    for i in range(len(nodes)):
        if state.get(i, white) == white:
            if not dfs(i):
                return False
    return True


def _decode_gltf_buffer_bytes(doc: dict[str, Any], gltf_dir: Path) -> list[bytes]:
    out: list[bytes] = []
    for buf in list(doc.get("buffers") or []):
        uri = str(buf.get("uri") or "")
        if uri.startswith("data:") and ";base64," in uri:
            out.append(base64.b64decode(uri.split(";base64,", 1)[1]))
        elif uri and (gltf_dir / uri).exists():
            out.append((gltf_dir / uri).read_bytes())
        else:
            out.append(b"")
    return out


def _parse_stl_triangles(raw: bytes, grid: NodeGrid) -> list[tuple[tuple[float, float, float], tuple[float, float, float], tuple[float, float, float]]]:
    hdr_b = grid.get_int("stl_header_bytes")
    cnt_b = grid.get_int("stl_count_bytes")
    rec_b = grid.get_int("stl_triangle_record_bytes")
    vtx_b = grid.get_int("stl_vertex_bytes")
    tris: list[tuple[tuple[float, float, float], tuple[float, float, float], tuple[float, float, float]]] = []
    min_bin = hdr_b + cnt_b
    if len(raw) >= min_bin:
        (tri_count,) = struct.unpack("<I", raw[hdr_b:min_bin])
        if min_bin + tri_count * rec_b == len(raw) and tri_count > 0:
            off = min_bin
            for _ in range(tri_count):
                v1_start = off + vtx_b
                v2_start = v1_start + vtx_b
                v3_start = v2_start + vtx_b
                v1 = struct.unpack("<3f", raw[v1_start:v2_start])
                v2 = struct.unpack("<3f", raw[v2_start:v3_start])
                v3 = struct.unpack("<3f", raw[v3_start : v3_start + vtx_b])
                tris.append((v1, v2, v3))
                off += rec_b
            return tris
    # ASCII STL fallback
    text = raw.decode("utf-8", errors="ignore")
    v_pat = re.compile(r"vertex\s+([-+]?\d*\.?\d+(?:[eE][-+]?\d+)?)\s+([-+]?\d*\.?\d+(?:[eE][-+]?\d+)?)\s+([-+]?\d*\.?\d+(?:[eE][-+]?\d+)?)")
    verts = []
    for m in v_pat.finditer(text):
        gx, gy, gz = m.groups()
        verts.append((float(gx), float(gy), float(gz)))
    step = grid.get_int("vector_xyz_components")
    idx = 0
    while idx + step <= len(verts):
        v1, v2, v3 = verts[idx : idx + step]
        tris.append((v1, v2, v3))
        idx += step
    return tris


def run_skeletal_and_dfm_asset_probe(target: Path, output_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    """Verify skeletal glTF rigs (bone DAG, skin weights == 1.0, IBM counts) or watertight STL/DFM hardware artifacts."""
    resolved = target
    if not resolved.is_file():
        cands = (
            sorted(resolved.glob("*.gltf"))
            + sorted(resolved.glob("*.stl"))
            + sorted(resolved.glob("*dfm*.json"))
            + sorted(resolved.glob("*.json"))
        )
        if not cands:
            raise FileNotFoundError(f"No skeletal glTF, STL, or DFM manifest found at {target}")
        resolved = cands[0]

    suffix = resolved.suffix.lower()
    diagnostics: list[str] = []
    metrics: dict[str, Any] = {"target_suffix": suffix}
    r_digits = grid.get_int("metric_round_digits")

    if suffix == ".gltf":
        raw_text = resolved.read_text(encoding="utf-8")
        doc = json.loads(raw_text)
        nodes = list(doc.get("nodes") or [])
        skins = list(doc.get("skins") or [])
        accessors = list(doc.get("accessors") or [])
        bviews = list(doc.get("bufferViews") or [])
        buffers = _decode_gltf_buffer_bytes(doc, resolved.parent)
        meshes = list(doc.get("meshes") or [])
        anims = list(doc.get("animations") or [])

        joints_valid = bool(skins)
        ibm_matches = bool(skins)
        total_joints = 0
        for sk in skins:
            joints = [int(j) for j in list(sk.get("joints") or [])]
            total_joints += len(joints)
            if not joints or any(j < 0 or j >= len(nodes) for j in joints):
                joints_valid = False
            if "inverseBindMatrices" in sk:
                acc_i = int(sk["inverseBindMatrices"])
                if acc_i < 0 or acc_i >= len(accessors) or int(accessors[acc_i].get("count") or 0) != len(joints):
                    ibm_matches = False

        acyclic_ok = _check_node_dag_acyclic(nodes)
        has_skin_attrs = False
        weights_normalized_ok = True
        max_weight_err = 0.0
        w_tol = grid.get_float("rig_weight_sum_tolerance")
        f32_type = grid.get_int("spatial_gltf_float_component_type")
        f32_bytes = grid.get_int("spatial_float32_bytes")
        rgba_comp = grid.get_int("spatial_rgba_components")

        for mesh in meshes:
            for prim in list(mesh.get("primitives") or []):
                attrs = dict(prim.get("attributes") or {})
                if "JOINTS_0" in attrs and "WEIGHTS_0" in attrs:
                    has_skin_attrs = True
                    w_acc_idx = int(attrs["WEIGHTS_0"])
                    if 0 <= w_acc_idx < len(accessors):
                        acc = accessors[w_acc_idx]
                        bv_idx = acc.get("bufferView")
                        if bv_idx is not None and 0 <= int(bv_idx) < len(bviews) and int(acc.get("componentType") or 0) == f32_type:
                            bv = bviews[int(bv_idx)]
                            buf_i = int(bv.get("buffer") or 0)
                            if 0 <= buf_i < len(buffers) and buffers[buf_i]:
                                base_off = int(bv.get("byteOffset") or 0) + int(acc.get("byteOffset") or 0)
                                cnt = int(acc.get("count") or 0)
                                stride = int(bv.get("byteStride") or (rgba_comp * f32_bytes))
                                for v_i in range(cnt):
                                    pos = base_off + v_i * stride
                                    seg = buffers[buf_i][pos : pos + rgba_comp * f32_bytes]
                                    if len(seg) == rgba_comp * f32_bytes:
                                        w0, w1, w2, w3 = struct.unpack("<4f", seg)
                                        err = abs((w0 + w1 + w2 + w3) - 1.0)
                                        max_weight_err = max(max_weight_err, err)
                                        if err > w_tol:
                                            weights_normalized_ok = False

        anim_targets_ok = True
        for anim in anims:
            for ch in list(anim.get("channels") or []):
                tnode = dict(ch.get("target") or {}).get("node")
                if tnode is not None and (int(tnode) < 0 or int(tnode) >= len(nodes)):
                    anim_targets_ok = False

        checks = {
            "has_valid_skin_and_joints": joints_valid,
            "bone_hierarchy_acyclic": acyclic_ok,
            "inverse_bind_matrices_match_joints": ibm_matches,
            "mesh_has_joints_and_weights": has_skin_attrs,
            "skin_weights_normalized_to_one": has_skin_attrs and weights_normalized_ok,
            "animation_targets_valid": anim_targets_ok,
        }
        metrics["skins_count"] = len(skins)
        metrics["total_joints"] = total_joints
        metrics["max_weight_sum_error"] = round(max_weight_err, r_digits)
    elif suffix == ".stl":
        raw_bytes = resolved.read_bytes()
        tris = _parse_stl_triangles(raw_bytes, grid)
        edge_counts: dict[tuple[tuple[float, float, float], tuple[float, float, float]], int] = {}
        signed_vol_6 = 0.0
        xs: list[float] = []
        ys: list[float] = []
        zs: list[float] = []
        for v1, v2, v3 in tris:
            x1, y1, z1 = v1
            x2, y2, z2 = v2
            x3, y3, z3 = v3
            q1 = (round(x1, r_digits), round(y1, r_digits), round(z1, r_digits))
            q2 = (round(x2, r_digits), round(y2, r_digits), round(z2, r_digits))
            q3 = (round(x3, r_digits), round(y3, r_digits), round(z3, r_digits))
            for qa, qb in ((q1, q2), (q2, q3), (q3, q1)):
                edge_counts[(qa, qb)] = edge_counts.get((qa, qb), 0) + 1
            xs.extend((x1, x2, x3))
            ys.extend((y1, y2, y3))
            zs.extend((z1, z2, z3))
            signed_vol_6 += (
                x1 * (y2 * z3 - z2 * y3)
                - y1 * (x2 * z3 - z2 * x3)
                + z1 * (x2 * y3 - y2 * x3)
            )
        vol = signed_vol_6 / grid.get_float("stl_volume_divisor")
        unmatched_edges = sum(
            1 for (ea, eb), cnt in edge_counts.items()
            if cnt != 1 or edge_counts.get((eb, ea), 0) != 1
        )
        max_dim = max((max(xs) - min(xs)), (max(ys) - min(ys)), (max(zs) - min(zs))) if xs else 0.0
        min_dim = min((max(xs) - min(xs)), (max(ys) - min(ys)), (max(zs) - min(zs))) if xs else 0.0
        min_part = grid.get_float("dfm_min_part_mm")
        max_build = grid.get_float("dfm_max_build_volume_mm")
        checks = {
            "has_triangles": len(tris) > 0,
            "watertight_manifold_edges": len(tris) > 0 and unmatched_edges == 0,
            "positive_outward_volume": vol > 0.0,
            "within_build_volume_bounds": min_dim >= min_part and max_dim <= max_build,
        }
        metrics["triangles"] = len(tris)
        metrics["unmatched_edges"] = unmatched_edges
        metrics["volume_mm3"] = round(vol, r_digits)
        metrics["max_dimension_mm"] = round(max_dim, r_digits)
    else:
        raw_text = resolved.read_text(encoding="utf-8")
        doc = json.loads(raw_text)
        pii_hits = SECRET_OR_PII_RE.findall(raw_text)
        min_wall = grid.get_float("dfm_min_wall_thickness_mm")
        bom = list(doc.get("bom_items") or [])
        bom_ok = bool(bom) and all(bool(str(b.get("part_number") or "").strip()) and float(b.get("unit_cost_usd") or 0.0) >= 0.0 for b in bom)
        checks = {
            "schema_valid": str(doc.get("schema_id") or "") == "universal.manufacturing_dfm_audit.v1",
            "zero_erc_errors": int(doc.get("erc_errors") or 0) == 0,
            "zero_drc_errors": int(doc.get("drc_errors") or 0) == 0,
            "min_wall_thickness_met": float(doc.get("min_wall_thickness_mm") or 0.0) >= min_wall,
            "bom_structured_and_priced": bom_ok,
            "zero_pii_leaks": len(pii_hits) == 0,
            "zero_em_dash": "\u2014" not in raw_text,
        }
        metrics["bom_count"] = len(bom)

    if not all(checks.values()):
        diagnostics.append("Fix failing skeletal weight normalization, bone acyclicity, watertight manifold, or DFM checks.")

    return {
        "probe": "skeletal_and_dfm_asset_probe",
        "target": str(resolved),
        "passed": all(checks.values()),
        "score": _score_from_checks(checks, grid),
        "checks": checks,
        "metrics": metrics,
        "diagnostics": diagnostics,
    }


def run_accessibility_and_action_probe(target: Path, output_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    """Verify HTML WCAG 2.2 luminance contrast + semantic structure, or browser/computer-use quarantine & postconditions."""
    resolved = target
    if not resolved.is_file():
        cands = sorted(resolved.glob("*.html")) + sorted(resolved.glob("*action*.json")) + sorted(resolved.glob("*.json"))
        if not cands:
            raise FileNotFoundError(f"No HTML or browser action receipt found at {target}")
        resolved = cands[0]

    raw_text = resolved.read_text(encoding="utf-8")
    pii_hits = SECRET_OR_PII_RE.findall(raw_text)
    r_digits = grid.get_int("metric_round_digits")
    diagnostics: list[str] = []
    metrics: dict[str, Any] = {"target_suffix": resolved.suffix.lower(), "pii_hits": len(pii_hits)}

    if resolved.suffix.lower() in (".html", ".htm"):
        low = raw_text.lower()
        img_tags = re.findall(r"<img\b[^>]*>", raw_text, re.IGNORECASE)
        imgs_with_alt = sum(1 for tag in img_tags if "alt=" in tag.lower())
        bg_match = re.search(r"background(?:-color)?\s*:\s*(#[0-9a-fA-F]{3,6})", raw_text, re.IGNORECASE)
        fg_match = re.search(r"(?<![a-z-])color\s*:\s*(#[0-9a-fA-F]{3,6})", raw_text, re.IGNORECASE)
        contrast = _wcag_contrast_ratio(fg_match.group(1), bg_match.group(1), grid) if (fg_match and bg_match) else None
        min_contrast = grid.get_float("wcag_min_contrast_normal")
        max_bytes = grid.get_int("a11y_max_inline_html_bytes")
        payload_bytes = len(raw_text.encode("utf-8"))
        checks = {
            "has_html_lang": bool(re.search(r"<html\b[^>]*\blang=", low)),
            "has_responsive_viewport_meta": "name=\"viewport\"" in low or "name='viewport'" in low,
            "has_title_and_main_landmark": "<title>" in low and "<main" in low and "<h1" in low,
            "all_images_have_alt": imgs_with_alt == len(img_tags),
            "wcag_contrast_ratio_met": contrast is not None and contrast >= min_contrast,
            "payload_within_budget": payload_bytes <= max_bytes,
            "zero_pii_leaks": len(pii_hits) == 0,
            "zero_em_dash": "\u2014" not in raw_text,
        }
        metrics["wcag_contrast_ratio"] = round(contrast, r_digits) if contrast is not None else 0.0
        metrics["payload_bytes"] = payload_bytes
        metrics["images_checked"] = len(img_tags)
    else:
        doc = json.loads(raw_text)
        dom_excerpt = str(doc.get("observed_dom_excerpt") or "")
        invisible_count = sum(1 for ch in dom_excerpt if unicodedata.category(ch) == "Cf")
        lure_hits = len(INJECTION_LURE_RE.findall(dom_excerpt))
        pen = grid.get_int("action_lure_penalty_points")
        risk_score = min(grid.get_int("analog_scale_max"), (invisible_count + lure_hits) * pen)
        max_risk = grid.get_int("action_max_quarantine_risk")
        status = str(doc.get("execution_status") or "").lower()
        tier = str(doc.get("action_tier") or "read").lower()
        approved = bool(doc.get("explicit_owner_approval", False))
        before_h = str(doc.get("before_dom_sha256") or "")
        after_h = str(doc.get("after_dom_sha256") or "")
        quarantine_ok = (risk_score <= max_risk) or (status == "quarantined_halted")
        write_gate_ok = (tier == "read") or approved or (status == "quarantined_halted")
        postcond_ok = bool(before_h) and bool(after_h) and ((tier == "read") or (status == "quarantined_halted") or (before_h != after_h))
        checks = {
            "schema_valid": str(doc.get("schema_id") or "") == "universal.browser_action_receipt.v1",
            "pre_action_quarantine_enforced": quarantine_ok,
            "write_action_approval_enforced": write_gate_ok,
            "postcondition_hashes_verified": postcond_ok,
            "zero_pii_leaks": len(pii_hits) == 0,
            "zero_em_dash": "\u2014" not in raw_text,
        }
        metrics["quarantine_risk_score"] = risk_score
        metrics["invisible_unicode_count"] = invisible_count
        metrics["lure_pattern_hits"] = lure_hits
        metrics["action_tier"] = tier

    if not all(checks.values()):
        diagnostics.append("Resolve failing WCAG contrast/landmark checks or browser action quarantine/postcondition gates.")

    return {
        "probe": "accessibility_and_action_probe",
        "target": str(resolved),
        "passed": all(checks.values()),
        "score": _score_from_checks(checks, grid),
        "checks": checks,
        "metrics": metrics,
        "diagnostics": diagnostics,
    }


def run_migration_and_restore_probe(target: Path, output_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    """Execute LIVE isolated SQLite forward/idempotent/rollback migration checks OR sandbox backup-restore & RTO chaos drills."""
    resolved = target
    if not resolved.is_file():
        cands = (
            sorted(resolved.glob("*migration*.json"))
            + sorted(resolved.glob("*restore*.json"))
            + sorted(resolved.glob("*.sqlite"))
            + sorted(resolved.glob("*.json"))
        )
        if not cands:
            raise FileNotFoundError(f"No migration plan, restore drill spec, or SQLite backup found at {target}")
        resolved = cands[0]

    output_dir.mkdir(parents=True, exist_ok=True)
    diagnostics: list[str] = []
    metrics: dict[str, Any] = {}
    r_digits = grid.get_int("metric_round_digits")
    ms_scale = float(grid.get_int("ms_per_second"))

    if resolved.suffix.lower() in (".sqlite", ".db"):
        t0 = time.monotonic()
        sb_db = output_dir / f"sandbox_restore_{resolved.name}"
        shutil.copy2(resolved, sb_db)
        conn = sqlite3.connect(str(sb_db))
        try:
            integ = str(conn.execute("PRAGMA integrity_check").fetchone()[0]).lower()
            fk_rows = conn.execute("PRAGMA foreign_key_check").fetchall()
            tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'").fetchall()]
            total_rows = 0
            for tbl in tables:
                total_rows += int(conn.execute(f'SELECT COUNT(*) FROM "{tbl}"').fetchone()[0])
        finally:
            conn.close()
        rto_ms = (time.monotonic() - t0) * ms_scale
        checks = {
            "sandbox_copy_restored": sb_db.exists() and sb_db.stat().st_size > 0,
            "sqlite_integrity_ok": integ == "ok",
            "zero_foreign_key_violations": len(fk_rows) == 0,
            "tables_readable": len(tables) > 0,
            "rto_within_budget": rto_ms <= float(grid.get_int("dr_max_rto_ms")),
        }
        metrics = {
            "mode": "sqlite_restore_drill",
            "tables_count": len(tables),
            "total_rows_recovered": total_rows,
            "rto_ms": round(rto_ms, r_digits),
        }
    else:
        raw_text = resolved.read_text(encoding="utf-8")
        doc = json.loads(raw_text)
        schema = str(doc.get("schema_id") or "")
        pii_hits = SECRET_OR_PII_RE.findall(raw_text)
        if schema == "universal.schema_migration_plan.v1":
            sb_db = output_dir / "sandbox_migration_roundtrip.sqlite"
            if sb_db.exists():
                sb_db.unlink()
            seed_sql = str(doc.get("seed_sql") or "")
            up_sql = str(doc.get("up_sql") or "")
            down_sql = str(doc.get("down_sql") or "")
            verify_table = str(doc.get("verify_table") or "")
            idempotent_expected = bool(doc.get("expect_idempotent_up", True))
            conn = sqlite3.connect(str(sb_db))
            up_ok = False
            idem_ok = False
            down_ok = False
            seed_rows = 0
            post_up_rows = 0
            post_down_rows = 0
            post_up_integ = "fail"
            post_down_integ = "fail"
            try:
                conn.executescript(seed_sql)
                if verify_table:
                    seed_rows = int(conn.execute(f'SELECT COUNT(*) FROM "{verify_table}"').fetchone()[0])
                conn.executescript(up_sql)
                post_up_integ = str(conn.execute("PRAGMA integrity_check").fetchone()[0]).lower()
                if verify_table:
                    post_up_rows = int(conn.execute(f'SELECT COUNT(*) FROM "{verify_table}"').fetchone()[0])
                up_ok = post_up_integ == "ok" and post_up_rows == seed_rows
                if idempotent_expected:
                    conn.executescript(up_sql)
                    idem_rows = int(conn.execute(f'SELECT COUNT(*) FROM "{verify_table}"').fetchone()[0]) if verify_table else 0
                    idem_ok = idem_rows == post_up_rows
                else:
                    idem_ok = True
                if down_sql.strip():
                    conn.executescript(down_sql)
                    post_down_integ = str(conn.execute("PRAGMA integrity_check").fetchone()[0]).lower()
                    if verify_table:
                        post_down_rows = int(conn.execute(f'SELECT COUNT(*) FROM "{verify_table}"').fetchone()[0])
                    down_ok = post_down_integ == "ok" and post_down_rows == seed_rows
            except Exception as exc:
                diagnostics.append(f"SQLite migration execution failed: {exc}")
            finally:
                conn.close()
            checks = {
                "schema_valid": True,
                "forward_migration_conserves_rows_and_integrity": up_ok,
                "forward_migration_idempotent": idem_ok,
                "rollback_migration_roundtrip_clean": down_ok,
                "zero_pii_leaks": len(pii_hits) == 0,
                "zero_em_dash": "\u2014" not in raw_text,
            }
            metrics = {
                "mode": "migration_roundtrip",
                "seed_rows": seed_rows,
                "post_up_rows": post_up_rows,
                "post_down_rows": post_down_rows,
            }
        elif schema == "universal.restore_drill_spec.v1":
            t0 = time.monotonic()
            src_backup = Path(str(doc.get("backup_sqlite_path") or ""))
            exp_sha = str(doc.get("expected_sha256") or "").strip().lower()
            actual_sha = hashlib.sha256(src_backup.read_bytes()).hexdigest() if src_backup.exists() else ""
            sha_ok = (not exp_sha) or (actual_sha == exp_sha)
            sb_db = output_dir / f"chaos_restore_{src_backup.name or 'backup.sqlite'}"
            integ = "missing"
            rows_recovered = 0
            fault_recovered = False
            if src_backup.exists():
                shutil.copy2(src_backup, sb_db)
                # Inject simulated stale WAL sidecar fault in sandbox and verify clean recovery
                stale_wal = Path(str(sb_db) + "-wal")
                stale_wal.write_bytes(b"")
                conn = sqlite3.connect(str(sb_db))
                try:
                    integ = str(conn.execute("PRAGMA integrity_check").fetchone()[0]).lower()
                    tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'").fetchall()]
                    for tbl in tables:
                        rows_recovered += int(conn.execute(f'SELECT COUNT(*) FROM "{tbl}"').fetchone()[0])
                    fault_recovered = integ == "ok" and len(tables) > 0
                finally:
                    conn.close()
            rto_ms = (time.monotonic() - t0) * ms_scale
            checks = {
                "schema_valid": True,
                "backup_file_exists": src_backup.exists(),
                "backup_sha256_matches": sha_ok,
                "sandbox_restore_integrity_ok": integ == "ok",
                "chaos_fault_recovery_passed": fault_recovered,
                "rto_within_budget": rto_ms <= float(grid.get_int("dr_max_rto_ms")),
                "zero_pii_leaks": len(pii_hits) == 0,
                "zero_em_dash": "\u2014" not in raw_text,
            }
            metrics = {
                "mode": "chaos_restore_drill",
                "rows_recovered": rows_recovered,
                "rto_ms": round(rto_ms, r_digits),
                "backup_sha256": actual_sha,
            }
        else:
            checks = {"schema_valid": False}
            diagnostics.append("Provide universal.schema_migration_plan.v1, universal.restore_drill_spec.v1, or a .sqlite backup.")

    if not all(checks.values()) and not diagnostics:
        diagnostics.append("Fix failing migration roundtrip conservation, rollback, or backup restore integrity checks.")

    return {
        "probe": "migration_and_restore_probe",
        "target": str(resolved),
        "passed": all(checks.values()),
        "score": _score_from_checks(checks, grid),
        "checks": checks,
        "metrics": metrics,
        "diagnostics": diagnostics,
    }


def run_formal_and_dimensional_probe(target: Path, output_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    """Verify formal proof specs (sorry-free + optional Z3), scientific dilution/SI bounds, OpenAPI diffs, or SRE SLO math."""
    resolved = target
    if not resolved.is_file():
        cands = (
            sorted(resolved.glob("*.smt2"))
            + sorted(resolved.glob("*.lean"))
            + sorted(resolved.glob("*.tla"))
            + sorted(resolved.glob("*.json"))
        )
        if not cands:
            raise FileNotFoundError(f"No formal spec, protocol, contract diff, or SRE replay artifact found at {target}")
        resolved = cands[0]

    raw_text = resolved.read_text(encoding="utf-8")
    pii_hits = SECRET_OR_PII_RE.findall(raw_text)
    r_digits = grid.get_int("metric_round_digits")
    diagnostics: list[str] = []
    metrics: dict[str, Any] = {"target_suffix": resolved.suffix.lower(), "pii_hits": len(pii_hits)}

    if resolved.suffix.lower() in (".lean", ".tla", ".smt2", ".rs"):
        cheats = FORMAL_CHEAT_RE.findall(raw_text)
        obligations = FORMAL_ASSERT_RE.findall(raw_text)
        min_ob = grid.get_int("formal_min_obligations")
        z3_status = "not_applicable"
        z3_ok = True
        if resolved.suffix.lower() == ".smt2" and shutil.which("z3"):
            proc = subprocess.run(["z3", str(resolved)], capture_output=True, text=True, timeout=grid.get_int("subprocess_timeout_seconds"), check=False)
            z3_status = proc.stdout.strip() or proc.stderr.strip()
            z3_ok = proc.returncode == 0 and "unsat" in z3_status.lower()
        checks = {
            "zero_proof_cheat_tokens": len(cheats) == 0,
            "min_formal_obligations_present": len(obligations) >= min_ob,
            "smt_solver_verified_if_available": z3_ok,
            "zero_pii_leaks": len(pii_hits) == 0,
            "zero_em_dash": "\u2014" not in raw_text,
        }
        metrics["cheat_hits"] = len(cheats)
        metrics["obligations_found"] = len(obligations)
        metrics["z3_status"] = z3_status
    else:
        doc = json.loads(raw_text)
        schema = str(doc.get("schema_id") or "")
        if schema == "universal.formal_spec_receipt.v1":
            spec_body = str(doc.get("spec_source") or "")
            cheats = FORMAL_CHEAT_RE.findall(spec_body)
            verified_n = int(doc.get("verified_obligations") or 0)
            failed_n = int(doc.get("counterexamples_found") or 0)
            checks = {
                "schema_valid": True,
                "zero_proof_cheat_tokens": len(cheats) == 0,
                "min_obligations_verified": verified_n >= grid.get_int("formal_min_obligations"),
                "zero_counterexamples": failed_n == 0,
                "zero_pii_leaks": len(pii_hits) == 0,
                "zero_em_dash": "\u2014" not in raw_text,
            }
            metrics["verified_obligations"] = verified_n
        elif schema == "universal.scientific_protocol.v1":
            steps = list(doc.get("dilution_steps") or [])
            tol = grid.get_float("protocol_dilution_tolerance")
            min_t = grid.get_float("protocol_min_temp_c")
            max_t = grid.get_float("protocol_max_temp_c")
            max_ph = grid.get_float("protocol_max_ph")
            dil_ok = bool(steps)
            bounds_ok = True
            for st in steps:
                c1 = float(st.get("c1_molar") or 0.0)
                v1 = float(st.get("v1_ml") or 0.0)
                c2 = float(st.get("c2_molar") or 0.0)
                v2 = float(st.get("v2_ml") or 0.0)
                if c1 <= 0.0 or v1 <= 0.0 or c2 <= 0.0 or v2 <= 0.0:
                    dil_ok = False
                elif abs((c1 * v1) - (c2 * v2)) > tol:
                    dil_ok = False
                if "temp_c" in st:
                    tc = float(st["temp_c"])
                    if tc < min_t or tc > max_t:
                        bounds_ok = False
                if "ph" in st:
                    ph_v = float(st["ph"])
                    if ph_v < 0.0 or ph_v > max_ph:
                        bounds_ok = False
            refs = list(doc.get("primary_references") or [])
            refs_ok = bool(refs) and all(str(r).startswith("https://") or str(r).startswith("doi:") for r in refs)
            checks = {
                "schema_valid": True,
                "molar_dilution_conservation_exact": dil_ok,
                "temperature_and_ph_within_bounds": bounds_ok,
                "primary_references_cited": refs_ok,
                "zero_pii_leaks": len(pii_hits) == 0,
                "zero_em_dash": "\u2014" not in raw_text,
            }
            metrics["dilution_steps_checked"] = len(steps)
            metrics["references_count"] = len(refs)
        elif schema == "universal.api_contract_diff.v1":
            base_eps = dict(doc.get("baseline_endpoints") or {})
            cand_eps = dict(doc.get("candidate_endpoints") or {})
            major_bumped = bool(doc.get("major_version_bumped", False))
            breaking: list[str] = []
            for ep_key, b_spec in base_eps.items():
                if ep_key not in cand_eps:
                    breaking.append(f"removed_endpoint:{ep_key}")
                    continue
                c_spec = dict(cand_eps[ep_key] or {})
                b_req = set(str(x) for x in list(b_spec.get("required_request_fields") or []))
                c_req = set(str(x) for x in list(c_spec.get("required_request_fields") or []))
                for added_req in sorted(c_req - b_req):
                    breaking.append(f"new_required_param:{ep_key}:{added_req}")
                b_resp = set(str(x) for x in list(b_spec.get("response_fields") or []))
                c_resp = set(str(x) for x in list(c_spec.get("response_fields") or []))
                for dropped_resp in sorted(b_resp - c_resp):
                    breaking.append(f"removed_response_field:{ep_key}:{dropped_resp}")
            checks = {
                "schema_valid": True,
                "baseline_non_empty": len(base_eps) > 0,
                "backward_compatible_or_major_bumped": (len(breaking) == 0) or major_bumped,
                "zero_pii_leaks": len(pii_hits) == 0,
                "zero_em_dash": "\u2014" not in raw_text,
            }
            metrics["breaking_changes_count"] = len(breaking)
            metrics["breaking_changes"] = breaking
        elif schema == "universal.sre_incident_replay.v1":
            slo_target = float(doc.get("slo_target_ratio") or 0.0)
            win_min = float(doc.get("window_minutes") or 0.0)
            obs_bad_ratio = float(doc.get("observed_bad_ratio") or 0.0)
            decl_budget_min = float(doc.get("declared_error_budget_minutes") or -1.0)
            decl_burn = float(doc.get("declared_burn_rate") or -1.0)
            err_budget = 1.0 - slo_target
            calc_budget_min = win_min * err_budget
            calc_burn = (obs_bad_ratio / err_budget) if err_budget > 0.0 else 0.0
            tol = grid.get_float("sre_slo_math_tolerance")
            events = list(doc.get("timeline_events") or [])
            stamps = [str(e.get("timestamp_utc") or "") for e in events]
            ordered_ok = bool(events) and stamps == sorted(stamps)
            actions = list(doc.get("remediation_actions") or [])
            checks = {
                "schema_valid": True,
                "error_budget_math_exact": err_budget > 0.0 and abs(calc_budget_min - decl_budget_min) <= tol * max(1.0, calc_budget_min),
                "burn_rate_math_exact": err_budget > 0.0 and abs(calc_burn - decl_burn) <= tol * max(1.0, calc_burn),
                "timeline_chronologically_ordered": ordered_ok,
                "remediation_actions_recorded": len(actions) > 0,
                "zero_pii_leaks": len(pii_hits) == 0,
                "zero_em_dash": "\u2014" not in raw_text,
            }
            metrics["computed_budget_minutes"] = round(calc_budget_min, r_digits)
            metrics["computed_burn_rate"] = round(calc_burn, r_digits)
            metrics["events_count"] = len(events)
        else:
            checks = {"schema_valid": False}
            diagnostics.append("Provide .smt2/.lean/.tla or formal_spec_receipt.v1 / scientific_protocol.v1 / api_contract_diff.v1 / sre_incident_replay.v1.")

    if not all(checks.values()) and not diagnostics:
        diagnostics.append("Resolve failing formal proof, dimensional conservation, API contract compatibility, or SLO math checks.")

    return {
        "probe": "formal_and_dimensional_probe",
        "target": str(resolved),
        "passed": all(checks.values()),
        "score": _score_from_checks(checks, grid),
        "checks": checks,
        "metrics": metrics,
        "diagnostics": diagnostics,
    }


def run_eligibility_and_localization_probe(target: Path, output_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    """Verify grant/credit/insurance eligibility deadlines & boolean matrices OR multilingual localization parity & expansion limits."""
    resolved = target
    if not resolved.is_file():
        cands = (
            sorted(resolved.glob("*eligibility*.json"))
            + sorted(resolved.glob("*localization*.json"))
            + sorted(resolved.glob("*.json"))
        )
        if not cands:
            raise FileNotFoundError(f"No eligibility audit or localization bundle JSON found at {target}")
        resolved = cands[0]

    raw_text = resolved.read_text(encoding="utf-8")
    doc = json.loads(raw_text)
    schema = str(doc.get("schema_id") or "")
    pii_hits = SECRET_OR_PII_RE.findall(raw_text)
    r_digits = grid.get_int("metric_round_digits")
    diagnostics: list[str] = []
    metrics: dict[str, Any] = {"schema_id": schema, "pii_hits": len(pii_hits)}

    if schema == "universal.eligibility_audit.v1":
        programs = list(doc.get("programs") or [])
        today_utc = dt.datetime.now(dt.timezone.utc).date()
        urls_ok = bool(programs)
        deadlines_ok = bool(programs)
        verdict_ok = bool(programs)
        for prog in programs:
            if not str(prog.get("primary_url") or "").startswith("https://"):
                urls_ok = False
            dl = str(prog.get("deadline_iso") or "").strip().lower()
            if dl != "rolling":
                parsed = _parse_iso_date(dl)
                if parsed is None or parsed < today_utc:
                    deadlines_ok = False
            crit = dict(prog.get("required_criteria") or {})
            expected_elig = bool(crit) and all(bool(v) for v in crit.values())
            if bool(prog.get("declared_eligible")) != expected_elig:
                verdict_ok = False
        checks = {
            "schema_valid": True,
            "all_programs_have_https_primary_url": urls_ok,
            "all_deadlines_active_or_rolling": deadlines_ok,
            "eligibility_verdicts_match_criteria": verdict_ok,
            "zero_pii_leaks": len(pii_hits) == 0,
            "zero_em_dash": "\u2014" not in raw_text,
        }
        metrics["programs_audited"] = len(programs)
    elif schema == "universal.localization_bundle.v1":
        src_strings = dict(doc.get("source_strings") or {})
        locales = dict(doc.get("target_locales") or {})
        glossary = dict(doc.get("glossary") or {})
        max_exp = grid.get_float("localization_max_expansion_ratio")
        keys_ok = bool(src_strings) and bool(locales)
        placeholders_ok = True
        numbers_ok = True
        expansion_ok = True
        glossary_ok = True
        max_seen_exp = 0.0
        for loc_name, loc_map in locales.items():
            t_map = dict(loc_map or {})
            for key, s_val in src_strings.items():
                s_txt = str(s_val or "")
                if key not in t_map or not str(t_map.get(key) or "").strip():
                    keys_ok = False
                    continue
                t_txt = str(t_map[key])
                if set(PLACEHOLDER_TOKEN_RE.findall(s_txt)) != set(PLACEHOLDER_TOKEN_RE.findall(t_txt)):
                    placeholders_ok = False
                if set(NUMERIC_TOKEN_RE.findall(s_txt)) != set(NUMERIC_TOKEN_RE.findall(t_txt)):
                    numbers_ok = False
                ratio = float(len(t_txt)) / float(max(1, len(s_txt)))
                max_seen_exp = max(max_seen_exp, ratio)
                if ratio > max_exp:
                    expansion_ok = False
                loc_gloss = dict(glossary.get(loc_name) or {})
                for src_term, req_term in loc_gloss.items():
                    if src_term.lower() in s_txt.lower() and req_term.lower() not in t_txt.lower():
                        glossary_ok = False
        checks = {
            "schema_valid": True,
            "zero_missing_translation_keys": keys_ok,
            "format_placeholders_preserved": placeholders_ok,
            "numbers_and_currencies_preserved": numbers_ok,
            "text_expansion_within_ui_budget": expansion_ok,
            "glossary_terms_honored": glossary_ok,
            "zero_pii_leaks": len(pii_hits) == 0,
            "zero_em_dash": "\u2014" not in raw_text,
        }
        metrics["source_keys_count"] = len(src_strings)
        metrics["target_locales_count"] = len(locales)
        metrics["max_expansion_ratio"] = round(max_seen_exp, r_digits)
    else:
        checks = {"schema_valid": False}
        diagnostics.append("Provide universal.eligibility_audit.v1 or universal.localization_bundle.v1 JSON.")

    if not all(checks.values()) and not diagnostics:
        diagnostics.append("Fix failing eligibility deadline/criteria checks or localization placeholder/expansion parity errors.")

    return {
        "probe": "eligibility_and_localization_probe",
        "target": str(resolved),
        "passed": all(checks.values()),
        "score": _score_from_checks(checks, grid),
        "checks": checks,
        "metrics": metrics,
        "diagnostics": diagnostics,
    }
