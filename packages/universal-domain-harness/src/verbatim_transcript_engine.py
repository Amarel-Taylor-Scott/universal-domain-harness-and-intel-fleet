"""Verbatim Transcript Parser, Cross-Examination Impeachment Contradiction Detector,
Temporal Causal DAG Verifier, and Probe #31 (verbatim_transcript_and_causal_probe).

Zero hardcoded magic numeric literals (only canonical {0, 1, -1, 0.0, 1.0}); strictly domain-agnostic names.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
from pathlib import Path
from typing import Any

from .grid_kernel import NodeGrid

SECRET_OR_PII_RE = re.compile(
    r"(\b(?:sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{20,})\b"
    r"|-----BEGIN [A-Z ]+PRIVATE KEY-----"
    r"|\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b)"
)

SPEAKER_TURN_RE = re.compile(r"^(?:\[([^\]]+)\]\s*)?([A-Z][A-Z0-9_ .-]{1,40}|Q\.|A\.)\s*:\s*(.+)$")
QA_TURN_RE = re.compile(r"^(Q|A)\.\s+(.+)$")
ALLOWED_COUNTERFACTUAL_TAGS = {
    "but_for_necessary",
    "contributing_factor",
    "spurious_coincidence",
    "unknown",
}


def _utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _parse_iso_dt(raw: str) -> dt.datetime | None:
    text = str(raw or "").strip()
    if not text:
        return None
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        parsed = dt.datetime.fromisoformat(text)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=dt.timezone.utc)
        return parsed
    except Exception:
        return None


def _score_from_checks(checks: dict[str, bool], grid: NodeGrid) -> int:
    if not checks:
        return 0
    passed_count = sum(1 for v in checks.values() if v)
    return int(round((float(passed_count) / float(len(checks))) * float(grid.get_int("analog_scale_max"))))


def parse_verbatim_transcript_text(
    raw_text: str,
    exhibit_id: str,
    source_url: str,
    grid: NodeGrid,
) -> dict[str, Any]:
    """Parse raw verbatim transcript lines into SHA-256 content-addressed speaker turns with exact line ranges."""
    turns: list[dict[str, Any]] = []
    lines = str(raw_text or "").splitlines()
    current: dict[str, Any] | None = None
    turn_idx = 0

    for idx, raw_line in enumerate(lines, start=1):
        stripped = raw_line.strip()
        if not stripped:
            continue
        m_spk = SPEAKER_TURN_RE.match(stripped)
        m_qa = QA_TURN_RE.match(stripped) if not m_spk else None
        if m_spk:
            if current is not None:
                turns.append(current)
            turn_idx += 1
            ts_raw, spk, body = m_spk.groups()
            current = {
                "turn_id": f"T{turn_idx:04d}",
                "exhibit_id": exhibit_id,
                "source_url": source_url,
                "speaker": str(spk).strip(),
                "timestamp_utc": str(ts_raw or "").strip(),
                "line_start": idx,
                "line_end": idx,
                "text": str(body).strip(),
                "claims": [],
            }
        elif m_qa:
            if current is not None:
                turns.append(current)
            turn_idx += 1
            role, body = m_qa.groups()
            current = {
                "turn_id": f"T{turn_idx:04d}",
                "exhibit_id": exhibit_id,
                "source_url": source_url,
                "speaker": "EXAMINER" if role == "Q" else "WITNESS",
                "timestamp_utc": "",
                "line_start": idx,
                "line_end": idx,
                "text": str(body).strip(),
                "claims": [],
            }
        elif current is not None:
            current["text"] = f"{current['text']} {stripped}".strip()
            current["line_end"] = idx

    if current is not None:
        turns.append(current)

    for t in turns:
        t["turn_sha256"] = hashlib.sha256(
            f"{t['exhibit_id']}:{t['line_start']}-{t['line_end']}:{t['speaker']}:{t['text']}".encode("utf-8")
        ).hexdigest()

    return {
        "schema_id": "universal.verbatim_transcript_extract.v1",
        "parsed_at": _utc_now(),
        "exhibit_id": exhibit_id,
        "source_url": source_url,
        "exhibit_sha256": hashlib.sha256(str(raw_text or "").encode("utf-8")).hexdigest(),
        "turns_count": len(turns),
        "speakers": sorted({str(t["speaker"]) for t in turns}),
        "turns": turns,
    }


def detect_cross_examination_contradictions(turns: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Detect prior inconsistent statements (same speaker reversing a claim_key) and cross-exhibit impeachment conflicts."""
    indexed: list[tuple[str, str, str, str, str, str]] = []
    for t in turns:
        tid = str(t.get("turn_id") or "")
        spk = str(t.get("speaker") or "").strip()
        exh = str(t.get("exhibit_id") or "").strip()
        for c in list(t.get("claims") or []):
            ckey = str(c.get("claim_key") or "").strip().lower()
            cval = str(c.get("asserted_value") or "").strip().lower()
            subj = str(c.get("subject") or "").strip().lower()
            if ckey and cval:
                indexed.append((tid, spk, exh, subj, ckey, cval))

    conflicts: list[dict[str, Any]] = []
    for i in range(len(indexed)):
        tid_a, spk_a, exh_a, subj_a, key_a, val_a = indexed[i]
        for j in range(i + 1, len(indexed)):
            tid_b, spk_b, exh_b, subj_b, key_b, val_b = indexed[j]
            if subj_a == subj_b and key_a == key_b and val_a != val_b:
                ckind = "prior_inconsistent_statement" if spk_a.lower() == spk_b.lower() else "cross_exhibit_impeachment"
                conflicts.append(
                    {
                        "conflict_kind": ckind,
                        "subject": subj_a,
                        "claim_key": key_a,
                        "turn_a": tid_a,
                        "turn_b": tid_b,
                        "speaker_a": spk_a,
                        "speaker_b": spk_b,
                        "exhibit_a": exh_a,
                        "exhibit_b": exh_b,
                        "value_a": val_a,
                        "value_b": val_b,
                    }
                )
    return conflicts


def verify_causal_dag(
    moments: list[dict[str, Any]],
    causal_edges: list[dict[str, Any]],
) -> dict[str, Any]:
    """Verify causal DAG acyclicity, valid node references, counterfactual tags, and strict forward temporal arrow."""
    moment_map: dict[str, dt.datetime | None] = {}
    for m in moments:
        mid = str(m.get("moment_id") or "").strip()
        if mid:
            moment_map[mid] = _parse_iso_dt(str(m.get("t_start_utc") or ""))

    adj: dict[str, list[str]] = {mid: [] for mid in moment_map}
    indeg: dict[str, int] = {mid: 0 for mid in moment_map}
    dangling_refs: list[str] = []
    backwards_time_edges: list[str] = []
    invalid_counterfactuals: list[str] = []

    for e in causal_edges:
        src = str(e.get("cause_moment_id") or "").strip()
        dst = str(e.get("effect_moment_id") or "").strip()
        cf_tag = str(e.get("counterfactual_status") or "").strip().lower()
        if cf_tag not in ALLOWED_COUNTERFACTUAL_TAGS:
            invalid_counterfactuals.append(f"{src}->{dst}:{cf_tag}")
        if src not in moment_map or dst not in moment_map:
            dangling_refs.append(f"{src}->{dst}")
            continue
        adj[src].append(dst)
        indeg[dst] += 1
        t_src = moment_map[src]
        t_dst = moment_map[dst]
        if t_src is not None and t_dst is not None and t_src > t_dst:
            backwards_time_edges.append(f"{src}->{dst}")

    # Kahn topological sort to guarantee strict acyclicity
    queue = [n for n, d in indeg.items() if d == 0]
    visited = 0
    while queue:
        cur = queue.pop(0)
        visited += 1
        for nxt in adj.get(cur, []):
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                queue.append(nxt)

    acyclic = visited == len(moment_map)
    return {
        "acyclic": acyclic,
        "dangling_refs": dangling_refs,
        "backwards_time_edges": backwards_time_edges,
        "invalid_counterfactuals": invalid_counterfactuals,
        "edge_count": len(causal_edges),
        "node_count": len(moment_map),
    }


def run_verbatim_transcript_and_causal_probe(target: Path, output_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    """Probe #31: Audit verbatim speaker-turn lineage, zero missed impeachment conflicts, and temporally-ordered causal DAG."""
    resolved = target
    if not resolved.is_file():
        cands = sorted(resolved.glob("*transcript*.json")) + sorted(resolved.glob("*causal*.json")) + sorted(resolved.glob("*.json"))
        if not cands:
            raise FileNotFoundError(f"No verbatim transcript & causal audit JSON found at {target}")
        resolved = cands[0]

    raw_text = resolved.read_text(encoding="utf-8")
    doc = json.loads(raw_text)
    pii_hits = SECRET_OR_PII_RE.findall(raw_text)
    turns = list(doc.get("turns") or [])
    moments = list(doc.get("moments") or [])
    causal_edges = list(doc.get("causal_edges") or [])

    min_turns = grid.get_int("verbatim_min_turns")
    min_edges = grid.get_int("causal_min_edges")

    turns_grounded = bool(turns)
    for t in turns:
        exh_ok = bool(str(t.get("exhibit_id") or "").strip())
        spk_ok = bool(str(t.get("speaker") or "").strip())
        txt_ok = bool(str(t.get("text") or "").strip())
        sha_ok = bool(str(t.get("turn_sha256") or "").strip())
        ls = int(t.get("line_start") or 0)
        le = int(t.get("line_end") or 0)
        if not (exh_ok and spk_ok and txt_ok and sha_ok and ls >= 1 and le >= ls):
            turns_grounded = False

    computed_impeachments = detect_cross_examination_contradictions(turns)
    declared_pairs = {
        tuple(sorted((str(c.get("turn_a") or ""), str(c.get("turn_b") or ""))))
        for c in list(doc.get("declared_contradictions") or [])
    }
    missed_impeachments = [
        c for c in computed_impeachments
        if tuple(sorted((c["turn_a"], c["turn_b"]))) not in declared_pairs
    ]

    dag_audit = verify_causal_dag(moments, causal_edges)

    checks = {
        "schema_valid": str(doc.get("schema_id") or "") == "universal.verbatim_transcript_causal_audit.v1",
        "min_verbatim_turns_met": len(turns) >= min_turns,
        "every_turn_line_and_sha256_grounded": turns_grounded,
        "zero_missed_impeachment_contradictions": len(missed_impeachments) == 0,
        "min_causal_edges_met": len(causal_edges) >= min_edges,
        "causal_dag_strictly_acyclic": bool(dag_audit["acyclic"]),
        "causal_edges_strictly_forward_in_time": len(dag_audit["backwards_time_edges"]) == 0,
        "zero_dangling_causal_references": len(dag_audit["dangling_refs"]) == 0,
        "counterfactual_tags_explicit": len(dag_audit["invalid_counterfactuals"]) == 0,
        "zero_pii_or_secret_leaks": len(pii_hits) == 0,
        "zero_em_dash": "\u2014" not in raw_text,
    }
    diagnostics: list[str] = []
    if not checks["zero_missed_impeachment_contradictions"]:
        diagnostics.append(f"Missed {len(missed_impeachments)} prior inconsistent statements or cross-exhibit impeachments.")
    if not checks["causal_dag_strictly_acyclic"]:
        diagnostics.append("Causal graph contains a cycle; break circular reasoning before promotion.")
    if not checks["causal_edges_strictly_forward_in_time"]:
        diagnostics.append(f"Causal edges violate temporal arrow (cause after effect): {dag_audit['backwards_time_edges']}")

    return {
        "probe": "verbatim_transcript_and_causal_probe",
        "target": str(resolved),
        "passed": all(checks.values()),
        "score": _score_from_checks(checks, grid),
        "checks": checks,
        "metrics": {
            "turns_count": len(turns),
            "computed_impeachments_count": len(computed_impeachments),
            "missed_impeachments_count": len(missed_impeachments),
            "causal_edges_count": len(causal_edges),
            "backwards_time_edges_count": len(dag_audit["backwards_time_edges"]),
            "pii_hits": len(pii_hits),
        },
        "diagnostics": diagnostics,
    }
