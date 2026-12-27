"""Opt-in public Intel writeback publisher with strict private-boundary guard."""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from .grid_kernel import NodeGrid


class WritebackPublisher:
    """Pre-checks and optionally publishes verified general discoveries back to Intel."""

    def __init__(self, grid: NodeGrid) -> None:
        self.grid = grid
        self.base_url = str(grid.get("intel_base_url")).rstrip("/")

    def _load_key(self) -> tuple[str, str]:
        for key_param in ("sender_key_file", "fallback_sender_key_file"):
            p = Path(os.path.expanduser(str(self.grid.get(key_param))))
            if p.exists():
                meta = json.loads(p.read_text(encoding="utf-8"))
                tok = str(meta.get("key") or meta.get("sender_key") or meta.get("token") or "").strip()
                if tok:
                    return str(meta.get("handle") or ""), tok
        return "", ""

    def _post(self, path: str, payload: dict[str, Any], token: str = "") -> tuple[bool, dict[str, Any]]:
        headers = {
            "User-Agent": str(self.grid.get("user_agent")),
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        if token:
            headers["Authorization"] = f"Bearer {token}"
        req = urllib.request.Request(
            f"{self.base_url}{path}",
            data=json.dumps(payload).encode("utf-8"),
            method="POST",
            headers=headers,
        )
        try:
            with urllib.request.urlopen(req, timeout=self.grid.get_int("http_timeout_seconds")) as resp:
                return True, json.loads(resp.read().decode("utf-8", "replace"))
        except urllib.error.HTTPError as exc:
            raw = exc.read().decode("utf-8", "replace")
            try:
                return False, json.loads(raw)
            except Exception:
                return False, {"http_error": int(exc.code)}
        except Exception as exc:
            return False, {"error": type(exc).__name__}

    def publish_candidate(
        self,
        candidate_bit: dict[str, Any],
        is_private_workspace_data: bool = True,
        execute_live: bool = False,
    ) -> dict[str, Any]:
        """Never leaks private data to public Intel; pre-checks via /bits/check first."""
        if is_private_workspace_data:
            return {"published": False, "reason": "blocked_private_boundary"}

        ok_chk, chk_resp = self._post("/bits/check", {"bit": candidate_bit})
        if not ok_chk:
            return {"published": False, "reason": "precheck_http_error", "response": chk_resp}
        score = int(chk_resp.get("value_score") or chk_resp.get("score") or 0)
        left_out = chk_resp.get("left_out") or []
        valid = bool(chk_resp.get("valid", chk_resp.get("ok", False)))
        if not valid or left_out or score < self.grid.get_int("usable_confidence_floor"):
            return {"published": False, "reason": "precheck_rejected", "score": score, "left_out": left_out}

        if not execute_live:
            return {"published": False, "dry_run_passed": True, "score": score}

        handle, tok = self._load_key()
        if not tok:
            return {"published": False, "reason": "missing_sender_key", "score": score}
        ok_sub, sub_resp = self._post("/bits", {"bits": [candidate_bit]}, token=tok)
        return {"published": ok_sub, "handle": handle, "score": score, "response": sub_resp}
