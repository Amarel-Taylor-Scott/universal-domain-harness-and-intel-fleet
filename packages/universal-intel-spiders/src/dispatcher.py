"""Live intelligence submission, enrichment, artifact upload, and backpressure dispatcher.

Manages sender key persistence (chmod 0600, never printed), /mine.json queue-room
backpressure, /bits/check pre-scoring, /bits submission, /bits/add enrichment,
and /files inline artifact upload.
"""
from __future__ import annotations

import json
import os
import stat
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from .grid_config import NodeGrid
from .http_client import sha256_text
from .state_ledger import StateLedger


class IntelDispatcher:
    """Queue-aware, paced remote API dispatcher for intel.teleionlabs.com."""

    def __init__(self, grid: NodeGrid, ledger: StateLedger, dry_run: bool = False) -> None:
        self.grid = grid
        self.ledger = ledger
        self.dry_run = dry_run
        self.base_url = str(grid.get("intel_base_url")).rstrip("/")
        self._last_call = 0.0
        self._units = dict(grid.get("time_unit_seconds"))
        self._sender_handle = ""
        self._sender_key = ""
        self._host_submissions: dict[str, int] = {}

    def _pace(self) -> None:
        spacing = float(self.grid.get_int("intel_api_spacing_ms")) / float(self._units["ms_per_second"])
        elapsed = time.monotonic() - self._last_call
        if self._last_call > 0.0 and elapsed < spacing:
            time.sleep(spacing - elapsed)
        self._last_call = time.monotonic()

    def _api_request(
        self,
        method: str,
        path: str,
        payload: dict[str, Any] | None = None,
        require_auth: bool = False,
    ) -> tuple[bool, int, dict[str, Any]]:
        self._pace()
        url = f"{self.base_url}{path}"
        headers = {
            "User-Agent": str(self.grid.get("user_agent")),
            "Accept": "application/json",
        }
        if require_auth:
            if not self._sender_key:
                self.ensure_sender_key()
            headers["Authorization"] = f"Bearer {self._sender_key}"
        data_bytes = None
        if payload is not None:
            headers["Content-Type"] = "application/json"
            data_bytes = json.dumps(payload).encode("utf-8")
        max_attempts = self.grid.get_int("max_retries_transient") + 1
        backoff = self.grid.get_int("retry_backoff_base_seconds")
        server_min = int(self.grid.get("http_status_codes")["server_error_min"])
        last_code = 0
        last_parsed: dict[str, Any] = {}
        for attempt in range(max_attempts):
            self._pace()
            req = urllib.request.Request(url, data=data_bytes, method=method, headers=headers)
            try:
                with urllib.request.urlopen(req, timeout=self.grid.get_int("http_timeout_seconds")) as resp:
                    raw = resp.read().decode("utf-8", "replace")
                    return True, int(resp.status), json.loads(raw) if raw.strip() else {}
            except urllib.error.HTTPError as exc:
                last_code = int(exc.code)
                body = ""
                try:
                    body = exc.read().decode("utf-8", "replace")
                except Exception:
                    body = ""
                try:
                    last_parsed = json.loads(body) if body.strip() else {}
                except Exception:
                    last_parsed = {"raw_error": body}
                if last_code >= server_min and attempt + 1 < max_attempts:
                    time.sleep(backoff * (attempt + 1))
                    continue
                return False, last_code, last_parsed
            except Exception as exc:
                last_parsed = {"error": type(exc).__name__}
                if attempt + 1 < max_attempts:
                    time.sleep(backoff * (attempt + 1))
                    continue
                return False, 0, last_parsed
        return False, last_code, last_parsed

    def ensure_sender_key(self) -> str:
        """Load dedicated persistent spider sender key, or register once and store chmod 0600."""
        if self._sender_key:
            return self._sender_handle
        key_path = Path(os.path.expanduser(str(self.grid.get("sender_key_file"))))
        if key_path.exists():
            meta = json.loads(key_path.read_text(encoding="utf-8"))
            tok = str(meta.get("key") or meta.get("sender_key") or meta.get("token") or "").strip()
            if tok:
                self._sender_key = tok
                self._sender_handle = str(meta.get("handle") or self.grid.get("preferred_sender_handle"))
                return self._sender_handle

        preferred = str(self.grid.get("preferred_sender_handle"))
        ok, _status, resp = self._api_request("POST", "/senders", {"handle": preferred}, require_auth=False)
        tok = str(resp.get("key") or resp.get("sender_key") or resp.get("token") or "").strip()
        if ok and tok:
            key_path.parent.mkdir(parents=True, exist_ok=True)
            record = {"handle": str(resp.get("handle") or preferred), "key": tok}
            key_path.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
            os.chmod(key_path, stat.S_IRUSR | stat.S_IWUSR)
            self._sender_key = tok
            self._sender_handle = record["handle"]
            return self._sender_handle

        fallback = Path(os.path.expanduser(str(self.grid.get("fallback_sender_key_file"))))
        if fallback.exists():
            meta = json.loads(fallback.read_text(encoding="utf-8"))
            tok = str(meta.get("key") or meta.get("sender_key") or meta.get("token") or "").strip()
            if tok:
                self._sender_key = tok
                self._sender_handle = str(meta.get("handle") or "fallback-sender")
                return self._sender_handle
        raise RuntimeError(f"Could not load or register sender key: {resp}")

    def fetch_mine(self) -> dict[str, Any]:
        ok, _status, data = self._api_request("GET", "/mine.json", require_auth=True)
        return data if ok else {}

    def has_queue_capacity(self) -> tuple[bool, dict[str, Any]]:
        """Verify live queue room and own waiting count before submitting."""
        mine = self.fetch_mine()
        if not mine:
            return False, {"reason": "mine_unreachable"}
        queue_room = int(mine.get("queue_room", 0) or 0)
        bits = list(mine.get("bits") or [])
        own_waiting = sum(1 for b in bits if b.get("state") == "waiting")
        if queue_room < self.grid.get_int("min_queue_room_before_submit"):
            return False, {"reason": "queue_room_low", "queue_room": queue_room, "own_waiting": own_waiting}
        if own_waiting >= self.grid.get_int("max_waiting_own_before_pause"):
            return False, {"reason": "own_waiting_high", "queue_room": queue_room, "own_waiting": own_waiting}
        return True, {"queue_room": queue_room, "own_waiting": own_waiting, "handle": mine.get("handle")}

    def check_bit_remote(self, bit: dict[str, Any]) -> tuple[bool, int, dict[str, Any]]:
        """Call POST /bits/check to validate schema, left_out fields, and 7-dimension value score."""
        ok, _status, resp = self._api_request("POST", "/bits/check", {"bit": bit}, require_auth=False)
        if not ok:
            return False, 0, resp
        results = resp.get("results") or ([resp] if "ok" in resp or "value" in resp or "score" in resp else [])
        entry = results[0] if results else resp
        val_obj = entry.get("value") if isinstance(entry.get("value"), dict) else {}
        score = int(val_obj.get("score") or entry.get("score") or entry.get("value_score") or 0)
        left_out = entry.get("left_out") or resp.get("left_out") or {}
        gate_issue = entry.get("gate_issue") or entry.get("reason") or ""
        passed = bool(entry.get("ok", True)) and not left_out and not gate_issue and score >= self.grid.get_int("min_remote_check_score")
        return passed, score, entry

    def can_submit_for_host(self, host: str) -> bool:
        used = self._host_submissions.get(host, 0)
        return used < self.grid.get_int("max_submissions_per_host_per_run")

    def submit_bit(
        self,
        lane_id: str,
        bit: dict[str, Any],
        host: str,
        content_sha256: str,
        local_metrics: dict[str, Any],
        supersedes_url: str = "",
    ) -> tuple[bool, int, str, dict[str, Any]]:
        """Pre-check remotely and submit one verified bit via POST /bits."""
        if not self.can_submit_for_host(host):
            return False, 0, "", {"skipped": "per_host_run_cap"}
        check_ok, score, check_resp = self.check_bit_remote(bit)
        if not check_ok:
            self.ledger.record_submission(
                lane_id, "new_bit", str(bit.get("link", "")), host, str(bit.get("title", "")),
                content_sha256, local_metrics, score, False, False, "", "precheck_failed",
                str(check_resp.get("gate_issue") or check_resp.get("left_out") or "low_score"),
                bit, check_resp, supersedes_url=supersedes_url,
            )
            return False, score, "", check_resp

        if self.dry_run or not self.grid.get_bool("enable_remote_submissions"):
            self.ledger.record_submission(
                lane_id, "new_bit_dry", str(bit.get("link", "")), host, str(bit.get("title", "")),
                content_sha256, local_metrics, score, True, False, "", "dry_run_pass", "",
                bit, check_resp, supersedes_url=supersedes_url,
            )
            return True, score, "dry_run", check_resp

        ok, _status, resp = self._api_request("POST", "/bits", {"bits": [bit]}, require_auth=True)
        remote_id = ""
        state = "error"
        refusal = ""
        if ok:
            rows = resp.get("results") or resp.get("bits") or resp.get("waiting") or []
            first = rows[0] if isinstance(rows, list) and rows else resp
            remote_id = str(first.get("id") or first.get("bit") or "")
            state = str(first.get("state") or ("waiting" if resp.get("waiting") or resp.get("ok") else "submitted"))
            refusal = str(first.get("reason") or "")
            self._host_submissions[host] = self._host_submissions.get(host, 0) + 1
        else:
            refusal = str(resp.get("error") or resp.get("reason") or "http_submit_failed")

        self.ledger.record_submission(
            lane_id, "new_bit", str(bit.get("link", "")), host, str(bit.get("title", "")),
            content_sha256, local_metrics, score, True, ok, remote_id, state, refusal,
            bit, resp, supersedes_url=supersedes_url,
        )
        return ok, score, remote_id, resp

    def submit_enrichment(
        self,
        lane_id: str,
        target_bit_id: str,
        addition: dict[str, Any],
    ) -> tuple[bool, dict[str, Any]]:
        """Submit deduplicated enrichment via POST /bits/add."""
        digest = sha256_text(json.dumps(addition, sort_keys=True))
        if self.ledger.has_enrichment(target_bit_id, digest):
            return False, {"skipped": "already_enriched"}
        if self.dry_run or not self.grid.get_bool("enable_remote_submissions"):
            self.ledger.record_enrichment(lane_id, target_bit_id, digest, False, "dry_run", addition, {})
            return True, {"dry_run": True}

        ok, _status, resp = self._api_request("POST", "/bits/add", {"additions": [addition]}, require_auth=True)
        state = "waiting" if ok else "error"
        self.ledger.record_enrichment(lane_id, target_bit_id, digest, ok, state, addition, resp)
        return ok, resp

    def attach_inline_artifact(
        self,
        lane_id: str,
        target_bit_id: str,
        artifact_name: str,
        text_body: str,
    ) -> tuple[bool, dict[str, Any]]:
        """Attach a compact SHA-256 plain-text artifact via POST /files."""
        if not self.grid.get_bool("enable_inline_file_attachments"):
            return False, {"skipped": "inline_attachments_disabled"}
        encoded = text_body.encode("utf-8")
        if len(encoded) > self.grid.get_int("max_raw_file_bytes_inline"):
            return False, {"skipped": "artifact_too_large"}
        digest = sha256_text(text_body)
        if self.ledger.has_artifact(target_bit_id, digest):
            return False, {"skipped": "already_attached"}
        if self.dry_run or not self.grid.get_bool("enable_remote_submissions"):
            self.ledger.record_artifact(lane_id, target_bit_id, digest, artifact_name, len(encoded), False, {"dry_run": True})
            return True, {"dry_run": True}

        payload = {"bit": target_bit_id, "name": artifact_name, "text": text_body}
        ok, _status, resp = self._api_request("POST", "/files", payload, require_auth=True)
        self.ledger.record_artifact(lane_id, target_bit_id, digest, artifact_name, len(encoded), ok, resp)
        return ok, resp

    def query_items(self, query_text: str) -> list[dict[str, Any]]:
        """Query live /items.json normalizing hyphens to spaces so FTS5 never treats them as NOT."""
        normalized = query_text.replace("-", " ").strip()
        q = urllib.parse.urlencode({"q": normalized})
        ok, _status, data = self._api_request("GET", f"/items.json?{q}", require_auth=False)
        if not ok:
            return []
        return list(data.get("items") or [])

    def fetch_public_json_endpoint(self, path: str) -> dict[str, Any]:
        ok, _status, data = self._api_request("GET", path, require_auth=False)
        return data if ok else {}
