"""Dual-stage local quality, privacy, and exact source-proof evaluator.

Reuses the live production gate (intel_gate.check) and exact page measurement
algorithm (intel_checker.measure) locally before any candidate reaches remote APIs.
"""
from __future__ import annotations

import re
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .grid_config import NodeGrid


MARKUP_ANGLE_RE = re.compile(r"[<>#\[\]|~]")
RAW_URL_RE = re.compile(r"https?://\S+")
EM_EN_DASH_RE = re.compile(r"\s*[\u2014\u2013]\s*")
WHITESPACE_RE = re.compile(r"\s+")
NON_WORD_CAT_RE = re.compile(r"[^a-zA-Z0-9 ]+")
FALLBACK_PII_RE = re.compile(
    r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}"
    r"|\b(?:sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})\b"
    r"|-----BEGIN [A-Z ]+PRIVATE KEY-----",
    re.I,
)
FALLBACK_WORD_RE = re.compile(r"[a-z0-9]{2,}", re.I)
FALLBACK_NUM_RE = re.compile(r"\d+(?:\.\d+)?")


class _StandaloneGateFallback:
    """Pure-stdlib safety firewall used when external intel_gate is not present (e.g., CI runners)."""

    @staticmethod
    def check(bit: dict[str, Any]) -> tuple[dict[str, Any] | None, str]:
        blob = " ".join(str(bit.get(k) or "") for k in ("title", "short", "text"))
        if FALLBACK_PII_RE.search(blob):
            return None, "pii_or_secret_detected"
        if not str(bit.get("link") or "").startswith("https://"):
            return None, "non_https_link"
        return bit, ""


class _StandaloneCheckerFallback:
    """Pure-stdlib literal word and numeric backing-page overlap evaluator."""

    @staticmethod
    def words_of(text: str) -> list[str]:
        return [w.lower() for w in FALLBACK_WORD_RE.findall(str(text or ""))]

    @classmethod
    def measure(cls, bit: dict[str, Any], backing_plain_text: str) -> dict[str, Any]:
        page_w = set(cls.words_of(backing_plain_text))
        title_w = cls.words_of(str(bit.get("title") or ""))
        body_w = cls.words_of(str(bit.get("text") or ""))
        title_share = float(sum(1 for w in title_w if w in page_w)) / float(max(1, len(title_w)))
        word_share = float(sum(1 for w in body_w if w in page_w)) / float(max(1, len(body_w)))
        bit_nums = FALLBACK_NUM_RE.findall(str(bit.get("text") or ""))
        page_nums = set(FALLBACK_NUM_RE.findall(str(backing_plain_text or "")))
        num_share: float | None = None
        if bit_nums:
            num_share = float(sum(1 for n in bit_nums if n in page_nums)) / float(len(bit_nums))
        return {"title": title_share, "share": word_share, "numbers": num_share, "why": ""}


@dataclass
class LocalEvalResult:
    passed: bool
    reason: str
    sanitized_bit: dict[str, Any]
    measure_metrics: dict[str, Any]


def sanitize_plain_prose(raw: str, max_chars: int) -> str:
    """Produce clean ASCII-friendly plain text free of em dashes, invisible Unicode, HTML tags, or extra URLs."""
    text = "".join(ch for ch in str(raw or "") if unicodedata.category(ch) != "Cf")
    text = EM_EN_DASH_RE.sub(", ", text)
    text = RAW_URL_RE.sub(" ", text)
    text = MARKUP_ANGLE_RE.sub(" ", text)
    text = text.replace("`", "").replace("*", "")
    text = WHITESPACE_RE.sub(" ", text).strip()
    if len(text) > max_chars:
        cut = text[:max_chars]
        text = cut.rsplit(" ", 1)[0] if " " in cut else cut
    return text.strip(" ,;:")


def sanitize_categories(raw_categories: list[str], max_count: int) -> list[str]:
    """Normalize categories to plain non-underscored words accepted by /bits/check."""
    out: list[str] = []
    seen: set[str] = set()
    for item in raw_categories:
        cleaned = NON_WORD_CAT_RE.sub(" ", str(item or "").replace("_", " ").replace("-", " "))
        cleaned = WHITESPACE_RE.sub(" ", cleaned).strip().lower()
        if not cleaned or cleaned in seen:
            continue
        seen.add(cleaned)
        out.append(cleaned)
        if len(out) >= max_count:
            break
    return out


def sanitize_labels(raw_labels: list[str], max_count: int) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for item in raw_labels:
        cleaned = re.sub(r"[^a-z0-9-]+", "-", str(item or "").lower()).strip("-")
        if not cleaned or cleaned in seen:
            continue
        seen.add(cleaned)
        out.append(cleaned)
        if len(out) >= max_count:
            break
    return out


class LocalBitEvaluator:
    """Evaluates candidate bits locally against production gate + exact page measurement."""

    def __init__(self, grid: NodeGrid) -> None:
        self.grid = grid
        tools_dir = str(grid.get("intel_tools_dir"))
        if tools_dir and Path(tools_dir).exists() and tools_dir not in sys.path:
            sys.path.insert(0, tools_dir)
        try:
            import intel_checker  # type: ignore
            import intel_gate  # type: ignore

            self._intel_gate: Any = intel_gate
            self._intel_checker: Any = intel_checker
        except Exception:
            self._intel_gate = _StandaloneGateFallback()
            self._intel_checker = _StandaloneCheckerFallback()

    def sanitize_bit(self, candidate: dict[str, Any]) -> dict[str, Any]:
        """Return a clean, schema-compliant bit envelope honoring all grid bounds."""
        bit = dict(candidate)
        bit["title"] = sanitize_plain_prose(str(bit.get("title") or ""), self.grid.get_int("max_title_chars"))
        bit["text"] = sanitize_plain_prose(str(bit.get("text") or ""), self.grid.get_int("max_text_chars"))
        if bit.get("short"):
            bit["short"] = sanitize_plain_prose(str(bit["short"]), self.grid.get_int("max_short_chars"))
        if isinstance(bit.get("categories"), list):
            bit["categories"] = sanitize_categories(bit["categories"], self.grid.get_int("max_categories_per_bit"))
        if isinstance(bit.get("labels"), list):
            bit["labels"] = sanitize_labels(bit["labels"], self.grid.get_int("max_labels_on_submit"))
        if isinstance(bit.get("asked_as"), list):
            max_asked = self.grid.get_int("max_asked_as_per_bit")
            asked_clean: list[str] = []
            seen_q: set[str] = set()
            for q in bit["asked_as"]:
                cq = sanitize_plain_prose(str(q), self.grid.get_int("max_short_chars"))
                low = cq.lower()
                if cq and low not in seen_q:
                    seen_q.add(low)
                    asked_clean.append(cq)
                if len(asked_clean) >= max_asked:
                    break
            bit["asked_as"] = asked_clean
        if "at" in bit and bit["at"]:
            import datetime as _dt
            today_iso = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%d")
            day_str = str(bit["at"])[: len("YYYY-MM-DD")]
            if re.fullmatch(r"\d{4}-\d{2}-\d{2}", day_str):
                bit["at"] = min(day_str, today_iso)
            else:
                bit["at"] = today_iso
        if "level" not in bit:
            bit["level"] = self.grid.get_int("default_submission_level")
        return bit

    def evaluate(self, candidate: dict[str, Any], backing_plain_text: str) -> LocalEvalResult:
        """Run production safety firewall + exact backing-page verification."""
        clean_bit = self.sanitize_bit(candidate)
        if len(clean_bit.get("text", "")) < self.grid.get_int("min_text_chars"):
            return LocalEvalResult(False, "text_below_min_chars", clean_bit, {})

        checked_bit, gate_reason = self._intel_gate.check(clean_bit)
        if checked_bit is None:
            return LocalEvalResult(False, f"gate_refused:{gate_reason}", clean_bit, {})

        page_words = len(self._intel_checker.words_of(backing_plain_text))
        if page_words < self.grid.get_int("min_plain_page_words"):
            return LocalEvalResult(
                False,
                "backing_page_too_few_plain_words",
                clean_bit,
                {"page_words": page_words},
            )

        metrics = self._intel_checker.measure(checked_bit, backing_plain_text)
        metrics["page_words"] = page_words
        if metrics.get("why"):
            return LocalEvalResult(False, f"checker_measure:{metrics['why']}", clean_bit, metrics)

        if self.grid.get_bool("strict_local_measure_gate"):
            if float(metrics.get("title", 0.0)) < self.grid.get_float("min_local_title_share"):
                return LocalEvalResult(False, "below_strict_title_share", clean_bit, metrics)
            if float(metrics.get("share", 0.0)) < self.grid.get_float("min_local_word_share"):
                return LocalEvalResult(False, "below_strict_word_share", clean_bit, metrics)
            nums = metrics.get("numbers")
            if nums is not None and float(nums) < self.grid.get_float("min_local_number_share"):
                return LocalEvalResult(False, "below_strict_number_share", clean_bit, metrics)

        return LocalEvalResult(True, "", clean_bit, metrics)

    def sanitize_enrichment(self, target_bit_id: str, addition: dict[str, Any]) -> dict[str, Any]:
        """Sanitize an existing-bit enrichment payload for POST /bits/add."""
        out: dict[str, Any] = {"bit": str(target_bit_id).strip()}
        if isinstance(addition.get("asked_as"), list):
            max_asked = self.grid.get_int("max_asked_as_per_bit")
            qs = [
                sanitize_plain_prose(str(q), self.grid.get_int("max_short_chars"))
                for q in addition["asked_as"]
            ]
            out["asked_as"] = [q for q in qs if q][:max_asked]
        if isinstance(addition.get("other_names"), list):
            max_names = self.grid.get_int("max_asked_as_per_bit")
            names = [
                sanitize_plain_prose(str(n), self.grid.get_int("max_title_chars"))
                for n in addition["other_names"]
            ]
            out["other_names"] = [n for n in names if n][:max_names]
        if isinstance(addition.get("labels"), list):
            out["labels"] = sanitize_labels(addition["labels"], self.grid.get_int("max_labels_on_add"))
        if isinstance(addition.get("attributes"), dict) and addition["attributes"]:
            out["attributes"] = addition["attributes"]
        if isinstance(addition.get("connections"), list) and addition["connections"]:
            out["connections"] = addition["connections"]
        return out
