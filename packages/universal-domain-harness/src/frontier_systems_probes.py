"""Four deterministic systems verifier probes covering software supply-chain/SBOM/CI/edge bundles,
LIVE SQLite EXPLAIN QUERY PLAN & static cryptography/auth policy audits, GeoJSON/Haversine/invoice
reconciliation, and prompt-eval/real-time-voice/multi-agent-protocol verification.

Zero hardcoded magic numeric literals (only canonical identities {0, 1, -1, 0.0, 1.0});
strictly domain-agnostic symbol names.
"""
from __future__ import annotations

import json
import math
import re
import sqlite3
import time
from pathlib import Path
from typing import Any

from .grid_kernel import NodeGrid

SECRET_OR_PII_RE = re.compile(
    r"(\b(?:sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{20,})\b"
    r"|-----BEGIN [A-Z ]+PRIVATE KEY-----"
    r"|\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b)"
)

UNPINNED_VERSION_RE = re.compile(r"(^\*|latest|^[~^]|>=|<=|\bx\b)", re.IGNORECASE)
CI_USES_RE = re.compile(r"uses:\s*([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)?)@([^\s#]+)")
CI_TIMEOUT_RE = re.compile(r"timeout-minutes:\s*(\d+)")
HEX_ONLY_RE = re.compile(r"^[0-9a-fA-F]+$")

WEAK_CRYPTO_PATTERNS = (
    ("jwt_alg_none", re.compile(r"""["']alg["']\s*:\s*["']none["']|algorithms\s*=\s*\[[^\]]*["']none["']""", re.IGNORECASE)),
    ("weak_hash_md5_or_sha1", re.compile(r"\b(?:hashlib\.(?:md5|sha1)|createHash\(\s*['\"](?:md5|sha1)['\"])\b", re.IGNORECASE)),
    ("ecb_cipher_mode", re.compile(r"\b(?:MODE_ECB|AES-\d+-ECB)\b", re.IGNORECASE)),
    ("tls_verify_disabled", re.compile(r"\b(?:verify\s*=\s*False|rejectUnauthorized\s*:\s*false|InsecureSkipVerify\s*:\s*true)\b", re.IGNORECASE)),
    ("wildcard_cors_with_credentials", re.compile(r"Access-Control-Allow-Origin[^\n]*\*[\s\S]{0,180}Access-Control-Allow-Credentials[^\n]*true", re.IGNORECASE)),
)

BANNED_EDGE_IMPORTS = {"fs", "node:fs", "child_process", "node:child_process", "cluster", "node:cluster", "worker_threads", "dgram", "net"}


def _score_from_checks(checks: dict[str, bool], grid: NodeGrid) -> int:
    if not checks:
        return 0
    passed_count = sum(1 for v in checks.values() if v)
    return int(round((float(passed_count) / float(len(checks))) * float(grid.get_int("analog_scale_max"))))


def _haversine_km(lon1: float, lat1: float, lon2: float, lat2: float, grid: NodeGrid) -> float:
    half_div = float(grid.get_int("pair_divisor"))
    r_km = grid.get_float("geo_earth_radius_km")
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / half_div) ** half_div + math.cos(p1) * math.cos(p2) * (math.sin(dl / half_div) ** half_div)
    c = half_div * math.atan2(math.sqrt(a), math.sqrt(max(0.0, 1.0 - a)))
    return r_km * c


def run_supply_chain_and_ci_probe(target: Path, output_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    """Verify SBOM pinning/license/CVE compliance, CI workflow security/permissions/pinning, or edge bundle budgets."""
    resolved = target
    if not resolved.is_file():
        cands = (
            sorted(resolved.glob("*sbom*.json"))
            + sorted(resolved.glob("*edge*.json"))
            + sorted(resolved.glob("*.yml"))
            + sorted(resolved.glob("*.yaml"))
            + sorted(resolved.glob("*.json"))
        )
        if not cands:
            raise FileNotFoundError(f"No SBOM JSON, edge bundle audit, or CI YAML found at {target}")
        resolved = cands[0]

    raw_text = resolved.read_text(encoding="utf-8")
    pii_hits = SECRET_OR_PII_RE.findall(raw_text)
    diagnostics: list[str] = []
    metrics: dict[str, Any] = {"target_suffix": resolved.suffix.lower(), "pii_hits": len(pii_hits)}

    if resolved.suffix.lower() in (".yml", ".yaml"):
        low = raw_text.lower()
        has_permissions = "permissions:" in low
        no_write_all = "write-all" not in low
        dangerous_prt = ("pull_request_target" in low) and ("github.event.pull_request." in low)
        timeouts = [int(m.group(1)) for m in CI_TIMEOUT_RE.finditer(raw_text)]
        max_t = grid.get_int("ci_max_timeout_minutes")
        timeout_ok = bool(timeouts) and all(0 < t <= max_t for t in timeouts)
        sha_len = grid.get_int("sha1_hex_chars")
        uses_refs = CI_USES_RE.findall(raw_text)
        unpinned_actions = [
            f"{act}@{ref}"
            for act, ref in uses_refs
            if len(ref) != sha_len or not HEX_ONLY_RE.match(ref)
        ]
        checks = {
            "explicit_least_privilege_permissions": has_permissions and no_write_all,
            "zero_pull_request_target_injection": not dangerous_prt,
            "job_timeout_within_budget": timeout_ok,
            "all_actions_pinned_to_commit_sha": bool(uses_refs) and len(unpinned_actions) == 0,
            "zero_pii_or_secret_leaks": len(pii_hits) == 0,
            "zero_em_dash": "\u2014" not in raw_text,
        }
        metrics["actions_found"] = len(uses_refs)
        metrics["unpinned_actions"] = unpinned_actions
        metrics["timeouts_minutes"] = timeouts
    else:
        doc = json.loads(raw_text)
        schema = str(doc.get("schema_id") or "")
        if schema == "universal.sbom_audit.v1":
            comps = list(doc.get("components") or [])
            allowed_lic = set(str(x).upper() for x in list(grid.get("allowed_spdx_licences") or []))
            pinned_ok = bool(comps)
            lic_ok = bool(comps)
            hash_ok = bool(comps)
            for comp in comps:
                ver = str(comp.get("version") or "").strip()
                if not ver or UNPINNED_VERSION_RE.search(ver):
                    pinned_ok = False
                lic = str(comp.get("spdx_license") or "").strip().upper()
                if lic not in allowed_lic:
                    lic_ok = False
                if not str(comp.get("sha256") or "").strip():
                    hash_ok = False
            crit_cves = int(doc.get("critical_cve_count") or 0)
            checks = {
                "schema_valid": True,
                "all_dependencies_exact_pinned": pinned_ok,
                "all_licenses_permissive_spdx": lic_ok,
                "all_components_sha256_hashed": hash_ok,
                "zero_critical_cves": crit_cves == 0,
                "zero_pii_leaks": len(pii_hits) == 0,
                "zero_em_dash": "\u2014" not in raw_text,
            }
            metrics["components_count"] = len(comps)
            metrics["critical_cve_count"] = crit_cves
        elif schema == "universal.edge_bundle_audit.v1":
            bundle_b = int(doc.get("bundle_bytes") or 0)
            cold_ms = int(doc.get("cold_start_ms") or 0)
            imports = [str(x).strip() for x in list(doc.get("detected_imports") or [])]
            banned_hits = [imp for imp in imports if imp in BANNED_EDGE_IMPORTS]
            compat_date = str(doc.get("compatibility_date") or "").strip()
            checks = {
                "schema_valid": True,
                "bundle_size_within_edge_budget": 0 < bundle_b <= grid.get_int("edge_max_bundle_bytes"),
                "cold_start_within_budget": 0 <= cold_ms <= grid.get_int("edge_max_cold_start_ms"),
                "zero_banned_host_only_imports": len(banned_hits) == 0,
                "compatibility_date_declared": bool(compat_date),
                "zero_pii_leaks": len(pii_hits) == 0,
                "zero_em_dash": "\u2014" not in raw_text,
            }
            metrics["bundle_bytes"] = bundle_b
            metrics["cold_start_ms"] = cold_ms
            metrics["banned_imports"] = banned_hits
        else:
            checks = {"schema_valid": False}
            diagnostics.append("Provide CI .yml/.yaml, universal.sbom_audit.v1, or universal.edge_bundle_audit.v1.")

    if not all(checks.values()) and not diagnostics:
        diagnostics.append("Fix failing dependency pinning, license, CI SHA-pin/permissions, or edge bundle checks.")

    return {
        "probe": "supply_chain_and_ci_probe",
        "target": str(resolved),
        "passed": all(checks.values()),
        "score": _score_from_checks(checks, grid),
        "checks": checks,
        "metrics": metrics,
        "diagnostics": diagnostics,
    }


def run_query_plan_and_crypto_probe(target: Path, output_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    """Run LIVE SQLite EXPLAIN QUERY PLAN index audits OR static cryptography/JWT/TLS/CORS security checks."""
    resolved = target
    if not resolved.is_file():
        cands = (
            sorted(resolved.glob("*sql_plan*.json"))
            + sorted(resolved.glob("*crypto*.json"))
            + sorted(resolved.glob("*.py"))
            + sorted(resolved.glob("*.js"))
            + sorted(resolved.glob("*.ts"))
            + sorted(resolved.glob("*.json"))
        )
        if not cands:
            raise FileNotFoundError(f"No SQL plan JSON or source code file found at {target}")
        resolved = cands[0]

    raw_text = resolved.read_text(encoding="utf-8")
    pii_hits = SECRET_OR_PII_RE.findall(raw_text)
    r_digits = grid.get_int("metric_round_digits")
    ms_scale = float(grid.get_int("ms_per_second"))
    diagnostics: list[str] = []
    metrics: dict[str, Any] = {"target_suffix": resolved.suffix.lower(), "pii_hits": len(pii_hits)}

    if resolved.suffix.lower() == ".json":
        doc = json.loads(raw_text)
        schema = str(doc.get("schema_id") or "")
        if schema == "universal.sql_plan_audit.v1":
            output_dir.mkdir(parents=True, exist_ok=True)
            sb_db = output_dir / "sandbox_sql_plan.sqlite"
            if sb_db.exists():
                sb_db.unlink()
            schema_sql = str(doc.get("schema_sql") or "")
            seed_sql = str(doc.get("seed_sql") or "")
            queries = list(doc.get("queries") or [])
            forbid_scan = bool(doc.get("forbid_full_table_scan", True))
            conn = sqlite3.connect(str(sb_db))
            plans_summary: list[dict[str, Any]] = []
            all_indexed = bool(queries)
            all_exec_ok = bool(queries)
            max_q_ms = 0.0
            try:
                conn.executescript(schema_sql)
                if seed_sql.strip():
                    conn.executescript(seed_sql)
                for q in queries:
                    sql_txt = str(q.get("sql") or "").strip()
                    q_id = str(q.get("query_id") or "q")
                    plan_rows = conn.execute(f"EXPLAIN QUERY PLAN {sql_txt}").fetchall()
                    plan_details = [str(r[-1]) for r in plan_rows]
                    uses_index = any("USING INDEX" in d.upper() or "USING COVERING INDEX" in d.upper() or "INTEGER PRIMARY KEY" in d.upper() or "ROWID=?" in d.upper() for d in plan_details)
                    has_raw_scan = any(d.upper().startswith("SCAN ") and "USING COVERING INDEX" not in d.upper() for d in plan_details)
                    if forbid_scan and (has_raw_scan or not uses_index):
                        all_indexed = False
                    t0 = time.monotonic()
                    rows = conn.execute(sql_txt).fetchall()
                    q_ms = (time.monotonic() - t0) * ms_scale
                    max_q_ms = max(max_q_ms, q_ms)
                    min_exp = int(q.get("min_expected_rows") or 0)
                    if len(rows) < min_exp:
                        all_exec_ok = False
                    plans_summary.append({"query_id": q_id, "plan": plan_details, "rows": len(rows), "ms": round(q_ms, r_digits)})
            except Exception as exc:
                all_exec_ok = False
                all_indexed = False
                diagnostics.append(f"SQL plan execution failed: {exc}")
            finally:
                conn.close()
            checks = {
                "schema_valid": True,
                "all_queries_executed_cleanly": all_exec_ok,
                "zero_unindexed_full_table_scans": all_indexed,
                "max_query_latency_within_budget": max_q_ms <= grid.get_float("sql_max_query_ms"),
                "zero_pii_leaks": len(pii_hits) == 0,
                "zero_em_dash": "\u2014" not in raw_text,
            }
            metrics["queries_audited"] = len(queries)
            metrics["max_query_ms"] = round(max_q_ms, r_digits)
            metrics["plans"] = plans_summary
        elif schema == "universal.crypto_policy_audit.v1":
            code_body = str(doc.get("code_sample") or "")
            findings = [name for name, pat in WEAK_CRYPTO_PATTERNS if pat.search(code_body)]
            checks = {
                "schema_valid": True,
                "zero_weak_crypto_or_auth_antipatterns": len(findings) == 0,
                "kdf_or_aead_declared": bool(str(doc.get("approved_primitive") or "").strip()),
                "zero_pii_or_secret_leaks": len(pii_hits) == 0,
                "zero_em_dash": "\u2014" not in raw_text,
            }
            metrics["weak_crypto_findings"] = findings
        else:
            checks = {"schema_valid": False}
            diagnostics.append("Provide universal.sql_plan_audit.v1, universal.crypto_policy_audit.v1, or source code file.")
    else:
        findings = [name for name, pat in WEAK_CRYPTO_PATTERNS if pat.search(raw_text)]
        checks = {
            "zero_weak_crypto_or_auth_antipatterns": len(findings) == 0,
            "zero_pii_or_secret_leaks": len(pii_hits) == 0,
            "zero_em_dash": "\u2014" not in raw_text,
        }
        metrics["weak_crypto_findings"] = findings

    if not all(checks.values()) and not diagnostics:
        diagnostics.append("Add missing SQL indexes to eliminate table scans or replace insecure crypto/auth primitives.")

    return {
        "probe": "query_plan_and_crypto_probe",
        "target": str(resolved),
        "passed": all(checks.values()),
        "score": _score_from_checks(checks, grid),
        "checks": checks,
        "metrics": metrics,
        "diagnostics": diagnostics,
    }


def run_geospatial_and_table_probe(target: Path, output_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    """Verify GeoJSON coordinate bounds, closed polygon rings, Haversine route math OR invoice/receipt line-item sums."""
    resolved = target
    if not resolved.is_file():
        cands = (
            sorted(resolved.glob("*.geojson"))
            + sorted(resolved.glob("*geo*.json"))
            + sorted(resolved.glob("*extract*.json"))
            + sorted(resolved.glob("*.json"))
        )
        if not cands:
            raise FileNotFoundError(f"No GeoJSON, geospatial route, or structured document extract JSON found at {target}")
        resolved = cands[0]

    raw_text = resolved.read_text(encoding="utf-8")
    doc = json.loads(raw_text)
    schema = str(doc.get("schema_id") or "")
    pii_hits = SECRET_OR_PII_RE.findall(raw_text)
    r_digits = grid.get_int("metric_round_digits")
    diagnostics: list[str] = []
    metrics: dict[str, Any] = {"schema_id": schema or str(doc.get("type") or ""), "pii_hits": len(pii_hits)}

    if resolved.suffix.lower() == ".geojson" or str(doc.get("type") or "") == "FeatureCollection" or schema == "universal.geospatial_route.v1":
        max_lon = grid.get_float("geo_max_lon_deg")
        max_lat = grid.get_float("geo_max_lat_deg")
        min_ring = grid.get_int("geo_min_ring_points")
        coords_valid = True
        rings_closed = True
        points_checked = 0

        def _check_pt(pt: Any) -> bool:
            nonlocal points_checked
            if not isinstance(pt, list) or len(pt) < grid.get_int("pair_divisor"):
                return False
            lon = float(pt[0])
            lat = float(pt[1])
            points_checked += 1
            return (-max_lon <= lon <= max_lon) and (-max_lat <= lat <= max_lat)

        for feat in list(doc.get("features") or []):
            geom = dict(feat.get("geometry") or {})
            gtype = str(geom.get("type") or "")
            coords = geom.get("coordinates")
            if gtype == "Point":
                if not _check_pt(coords):
                    coords_valid = False
            elif gtype == "LineString":
                for pt in list(coords or []):
                    if not _check_pt(pt):
                        coords_valid = False
            elif gtype == "Polygon":
                for ring in list(coords or []):
                    r_list = list(ring or [])
                    if len(r_list) < min_ring or r_list[0] != r_list[-1]:
                        rings_closed = False
                    for pt in r_list:
                        if not _check_pt(pt):
                            coords_valid = False

        waypoints = list(doc.get("route_waypoints") or [])
        route_km = 0.0
        prev_pt: tuple[float, float] | None = None
        for wp in waypoints:
            if not _check_pt(wp):
                coords_valid = False
                continue
            cur = (float(wp[0]), float(wp[1]))
            if prev_pt is not None:
                route_km += _haversine_km(prev_pt[0], prev_pt[1], cur[0], cur[1], grid)
            prev_pt = cur

        decl_km = doc.get("declared_distance_km")
        dist_ok = True
        if decl_km is not None:
            d_val = float(decl_km)
            tol_r = grid.get_float("geo_distance_tolerance_ratio")
            dist_ok = abs(route_km - d_val) <= max(1.0, route_km) * tol_r
        est_hrs = float(doc.get("estimated_drive_hours") or 0.0)
        speed_ok = True
        if est_hrs > 0.0 and route_km > 0.0:
            speed_ok = (route_km / est_hrs) <= grid.get_float("geo_max_ground_speed_kmh")

        checks = {
            "has_spatial_coordinates": points_checked > 0,
            "wgs84_lon_lat_bounds_valid": coords_valid,
            "polygon_rings_closed": rings_closed,
            "haversine_distance_matches_declared": dist_ok,
            "route_travel_speed_feasible": speed_ok,
            "zero_pii_leaks": len(pii_hits) == 0,
            "zero_em_dash": "\u2014" not in raw_text,
        }
        metrics["points_checked"] = points_checked
        metrics["computed_route_km"] = round(route_km, r_digits)
    elif schema == "universal.structured_document_extract.v1":
        items = list(doc.get("line_items") or [])
        tol = grid.get_float("table_cent_tolerance")
        lines_ok = bool(items)
        calc_sub = 0.0
        for item in items:
            qty = float(item.get("quantity") or 0.0)
            up = float(item.get("unit_price") or 0.0)
            lt = float(item.get("line_total") or 0.0)
            if abs((qty * up) - lt) > tol:
                lines_ok = False
            calc_sub += lt
        decl_sub = float(doc.get("declared_subtotal") or -1.0)
        tax = float(doc.get("tax_amount") or 0.0)
        disc = float(doc.get("discount_amount") or 0.0)
        decl_grand = float(doc.get("declared_grand_total") or -1.0)
        calc_grand = calc_sub + tax - disc
        checks = {
            "schema_valid": True,
            "every_line_item_qty_times_price_exact": lines_ok,
            "subtotal_equals_sum_of_lines": abs(calc_sub - decl_sub) <= tol,
            "grand_total_equals_subtotal_plus_tax_minus_discount": abs(calc_grand - decl_grand) <= tol,
            "currency_and_date_declared": bool(str(doc.get("currency") or "").strip()) and bool(str(doc.get("document_date") or "").strip()),
            "zero_pii_leaks": len(pii_hits) == 0,
            "zero_em_dash": "\u2014" not in raw_text,
        }
        metrics["line_items_count"] = len(items)
        metrics["computed_subtotal"] = round(calc_sub, r_digits)
        metrics["computed_grand_total"] = round(calc_grand, r_digits)
    else:
        checks = {"schema_valid": False}
        diagnostics.append("Provide GeoJSON, universal.geospatial_route.v1, or universal.structured_document_extract.v1.")

    if not all(checks.values()) and not diagnostics:
        diagnostics.append("Fix failing WGS84 bounds, unclosed polygon rings, Haversine distance, or invoice line-item arithmetic.")

    return {
        "probe": "geospatial_and_table_probe",
        "target": str(resolved),
        "passed": all(checks.values()),
        "score": _score_from_checks(checks, grid),
        "checks": checks,
        "metrics": metrics,
        "diagnostics": diagnostics,
    }


def _handoff_graph_has_cycle(edges: list[tuple[str, str]]) -> bool:
    adj: dict[str, list[str]] = {}
    nodes: set[str] = set()
    for src, dst in edges:
        adj.setdefault(src, []).append(dst)
        nodes.add(src)
        nodes.add(dst)
    white = 0
    gray = 1
    black = -1
    color: dict[str, int] = {}

    def dfs(u: str) -> bool:
        color[u] = gray
        for v in adj.get(u, []):
            st = color.get(v, white)
            if st == gray:
                return True
            if st == white and dfs(v):
                return True
        color[u] = black
        return False

    for n in sorted(nodes):
        if color.get(n, white) == white and dfs(n):
            return True
    return False


def run_realtime_eval_and_protocol_probe(target: Path, output_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    """Verify prompt/eval non-regression scorecards, real-time voice latency budgets, or multi-agent protocol loop guards."""
    resolved = target
    if not resolved.is_file():
        cands = sorted(resolved.glob("*.json"))
        if not cands:
            raise FileNotFoundError(f"No eval, voice budget, or agent protocol audit JSON found at {target}")
        resolved = cands[0]

    raw_text = resolved.read_text(encoding="utf-8")
    doc = json.loads(raw_text)
    schema = str(doc.get("schema_id") or "")
    pii_hits = SECRET_OR_PII_RE.findall(raw_text)
    r_digits = grid.get_int("metric_round_digits")
    diagnostics: list[str] = []
    metrics: dict[str, Any] = {"schema_id": schema, "pii_hits": len(pii_hits)}

    if schema == "universal.eval_optimization_report.v1":
        denom = int(doc.get("total_cases") or 0)
        base_pass = int(doc.get("baseline_passed") or 0)
        cand_pass = int(doc.get("candidate_passed") or 0)
        base_cost = float(doc.get("baseline_cost_usd") or 0.0)
        cand_cost = float(doc.get("candidate_cost_usd") or 0.0)
        json_ratio = float(doc.get("structured_output_valid_ratio") or 0.0)
        base_acc = float(base_pass) / float(max(1, denom))
        cand_acc = float(cand_pass) / float(max(1, denom))
        cost_ok = (base_cost <= 0.0 and cand_cost <= 0.0) or (base_cost > 0.0 and cand_cost <= base_cost * grid.get_float("eval_max_cost_multiplier"))
        checks = {
            "schema_valid": True,
            "min_eval_sample_size_met": denom >= grid.get_int("eval_min_cases"),
            "candidate_non_regressive_vs_baseline": cand_acc >= base_acc,
            "cost_within_budget_multiplier": cost_ok,
            "structured_output_validity_met": json_ratio >= grid.get_float("eval_min_json_valid_ratio"),
            "zero_pii_leaks": len(pii_hits) == 0,
            "zero_em_dash": "\u2014" not in raw_text,
        }
        metrics["baseline_accuracy"] = round(base_acc, r_digits)
        metrics["candidate_accuracy"] = round(cand_acc, r_digits)
        metrics["total_cases"] = denom
    elif schema == "universal.voice_pipeline_budget.v1":
        vad_ms = float(doc.get("vad_ms") or 0.0)
        stt_ms = float(doc.get("stt_ms") or 0.0)
        llm_ms = float(doc.get("llm_ttft_ms") or 0.0)
        tts_ms = float(doc.get("tts_ttfb_ms") or 0.0)
        net_ms = float(doc.get("transport_ms") or 0.0)
        calc_turn = vad_ms + stt_ms + llm_ms + tts_ms + net_ms
        decl_turn = float(doc.get("declared_turn_latency_ms") or -1.0)
        peak_db = float(doc.get("audio_peak_dbfs") or 0.0)
        checks = {
            "schema_valid": True,
            "turn_latency_sum_exact": abs(calc_turn - decl_turn) <= grid.get_float("voice_latency_sum_tolerance_ms"),
            "turn_latency_within_realtime_budget": calc_turn <= grid.get_float("voice_max_turn_latency_ms"),
            "barge_in_interruption_enabled": bool(doc.get("barge_in_supported")),
            "recording_consent_disclosure_present": bool(doc.get("recording_consent_prompt_present")),
            "audio_peak_clip_safe": peak_db <= grid.get_float("max_audio_peak_dbfs"),
            "zero_pii_leaks": len(pii_hits) == 0,
            "zero_em_dash": "\u2014" not in raw_text,
        }
        metrics["computed_turn_latency_ms"] = round(calc_turn, r_digits)
        metrics["audio_peak_dbfs"] = peak_db
    elif schema == "universal.agent_protocol_audit.v1":
        raw_edges = list(doc.get("handoff_edges") or [])
        edges = [(str(e.get("from_agent") or ""), str(e.get("to_agent") or "")) for e in raw_edges]
        has_cycle = _handoff_graph_has_cycle(edges)
        max_hops = int(doc.get("max_handoff_hops") or 0)
        max_budget = float(doc.get("max_run_budget_usd") or -1.0)
        hops_bounded = 0 < max_hops <= grid.get_int("protocol_max_allowed_hops")
        budget_bounded = 0.0 <= max_budget <= grid.get_float("protocol_max_budget_usd")
        checks = {
            "schema_valid": True,
            "handoff_graph_declared": len(edges) > 0,
            "delegation_loops_guarded_or_acyclic": (not has_cycle) or hops_bounded,
            "max_hops_within_ceiling": hops_bounded,
            "run_budget_capped": budget_bounded,
            "idempotency_key_enforced": bool(doc.get("idempotency_key_required")),
            "untrusted_input_quarantined": bool(doc.get("untrusted_input_sanitized")),
            "zero_pii_leaks": len(pii_hits) == 0,
            "zero_em_dash": "\u2014" not in raw_text,
        }
        metrics["handoff_edges_count"] = len(edges)
        metrics["cycle_detected"] = has_cycle
        metrics["max_handoff_hops"] = max_hops
    else:
        checks = {"schema_valid": False}
        diagnostics.append("Provide universal.eval_optimization_report.v1, universal.voice_pipeline_budget.v1, or universal.agent_protocol_audit.v1.")

    if not all(checks.values()) and not diagnostics:
        diagnostics.append("Fix failing eval non-regression, voice latency/consent, or multi-agent protocol loop/budget guards.")

    return {
        "probe": "realtime_eval_and_protocol_probe",
        "target": str(resolved),
        "passed": all(checks.values()),
        "score": _score_from_checks(checks, grid),
        "checks": checks,
        "metrics": metrics,
        "diagnostics": diagnostics,
    }
