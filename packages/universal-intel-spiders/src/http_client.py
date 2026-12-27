"""Polite, robots-respecting, rate-limited HTTP client with circuit-breaker cooldowns.

Strictly zero hardcoded timeouts, status codes, byte caps, or spacing literals.
"""
from __future__ import annotations

import hashlib
import html.parser
import json
import re
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from dataclasses import dataclass
from typing import Any

from .grid_config import NodeGrid
from .state_ledger import StateLedger, utc_epoch


GITHUB_BLOB_RE = re.compile(r"^/(?P<owner>[\w.-]+)/(?P<repo>[\w.-]+)/blob/(?P<branch>[\w.-]+)/(?P<path>.+)$")


class PlainTextExtractor(html.parser.HTMLParser):
    """Extracts plain visible text matching the live verification checker's HTML parser."""

    SKIP_TAGS = {"script", "style", "template", "svg", "noscript"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.skipping = ""

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        low = tag.lower()
        if low in self.SKIP_TAGS and not self.skipping:
            self.skipping = low
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        if low == "meta" and (attr_map.get("name") or attr_map.get("property") or "").lower() in (
            "description",
            "og:title",
            "og:description",
        ):
            self.parts.append(attr_map.get("content", ""))
        self.parts.append(" ")

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() not in self.SKIP_TAGS:
            self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == self.skipping:
            self.skipping = ""
        self.parts.append(" ")

    def handle_data(self, data: str) -> None:
        if not self.skipping:
            self.parts.append(data)


def html_to_plain_text(raw_html: str) -> str:
    parser = PlainTextExtractor()
    parser.feed(raw_html)
    parser.close()
    return re.sub(r"\s+", " ", " ".join(parser.parts)).strip()


def github_blob_to_raw(url: str) -> str:
    parsed = urllib.parse.urlsplit(url)
    host = (parsed.hostname or "").lower()
    if host in ("github.com", "www.github.com") and not parsed.query:
        match = GITHUB_BLOB_RE.fullmatch(parsed.path)
        if match:
            gd = match.groupdict()
            return f"https://raw.githubusercontent.com/{gd['owner']}/{gd['repo']}/{gd['branch']}/{gd['path']}"
    return ""


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", "replace")).hexdigest()


@dataclass
class FetchResult:
    ok: bool
    url: str
    final_url: str
    host: str
    status: int
    content_type: str
    raw_text: str
    plain_text: str
    sha256: str
    error: str = ""
    skipped_reason: str = ""


class PoliteHttpClient:
    """Rate-limited, robots-aware HTTP client shared across all spider streams."""

    def __init__(self, grid: NodeGrid, ledger: StateLedger) -> None:
        self.grid = grid
        self.ledger = ledger
        self._last_host_call: dict[str, float] = {}
        self._gh_token: str | None = None
        self._gh_token_checked = False
        self._codes = dict(grid.get("http_status_codes"))
        self._units = dict(grid.get("time_unit_seconds"))

    def _get_github_token(self) -> str:
        if self._gh_token_checked:
            return self._gh_token or ""
        self._gh_token_checked = True
        try:
            proc = subprocess.run(
                ["gh", "auth", "token"],
                capture_output=True,
                text=True,
                timeout=self.grid.get_int("http_timeout_seconds"),
                check=False,
            )
            tok = proc.stdout.strip()
            if proc.returncode == 0 and tok:
                self._gh_token = tok
        except Exception:
            self._gh_token = ""
        return self._gh_token or ""

    def _pace_host(self, host: str, is_intel_host: bool = False) -> None:
        spacing_key = "intel_api_spacing_ms" if is_intel_host else "min_host_spacing_ms"
        spacing_sec = float(self.grid.get_int(spacing_key)) / float(self._units["ms_per_second"])
        last = self._last_host_call.get(host, 0.0)
        elapsed = time.monotonic() - last
        if last > 0.0 and elapsed < spacing_sec:
            time.sleep(spacing_sec - elapsed)
        self._last_host_call[host] = time.monotonic()

    def _is_host_in_cooldown(self, host: str) -> bool:
        health = self.ledger.get_host_health(host)
        if not health:
            return False
        return float(health.get("cooldown_until_epoch", 0.0)) > utc_epoch()

    def _check_robots(self, url: str) -> bool:
        parsed = urllib.parse.urlsplit(url)
        host = (parsed.hostname or "").lower()
        if not host:
            return False
        if host in ("api.github.com", "raw.githubusercontent.com", "pypi.org", "registry.npmjs.org", "api.polyhaven.com", "api.fda.gov", "www.federalregister.gov", "earthquake.usgs.gov", "www.cisa.gov", "www.saferproducts.gov"):
            return True
        ttl_sec = float(self.grid.get_int("robots_cache_ttl_hours")) * float(self._units["hour"])
        cached = self.ledger.get_robots(host)
        now = utc_epoch()
        robots_txt = ""
        if cached and (now - float(cached["fetched_epoch"])) < ttl_sec:
            robots_txt = str(cached["robots_text"])
        else:
            robots_url = f"https://{host}/robots.txt"
            self._pace_host(host)
            req = urllib.request.Request(
                robots_url,
                headers={"User-Agent": str(self.grid.get("user_agent"))},
            )
            status = 0
            try:
                with urllib.request.urlopen(req, timeout=self.grid.get_int("http_timeout_seconds")) as resp:
                    status = int(resp.status)
                    raw = resp.read(self.grid.get_int("max_response_bytes"))
                    robots_txt = raw.decode("utf-8", "replace")
            except urllib.error.HTTPError as exc:
                status = int(exc.code)
                robots_txt = ""
            except Exception:
                status = 0
                robots_txt = ""
            self.ledger.save_robots(host, robots_txt, status)
        if not robots_txt.strip():
            return True
        rp = urllib.robotparser.RobotFileParser()
        rp.parse(robots_txt.splitlines())
        return rp.can_fetch(str(self.grid.get("user_agent")), url) and rp.can_fetch("*", url)

    def fetch_url(
        self,
        url: str,
        accept: str = "text/html, text/plain, application/json",
        extra_headers: dict[str, str] | None = None,
        respect_robots: bool = True,
        use_github_auth: bool = False,
        verify_checker_view: bool = False,
    ) -> FetchResult:
        """Fetch a public HTTPS resource politely with pacing, cooldowns, and robots checks."""
        target_url = github_blob_to_raw(url) if verify_checker_view and github_blob_to_raw(url) else url
        parsed = urllib.parse.urlsplit(target_url)
        host = (parsed.hostname or "").lower()
        if parsed.scheme != "https" or not host:
            return FetchResult(False, url, target_url, host, 0, "", "", "", "", error="non_https_url")
        if self._is_host_in_cooldown(host):
            return FetchResult(False, url, target_url, host, 0, "", "", "", "", skipped_reason="host_in_cooldown")
        if respect_robots and not self._check_robots(target_url):
            return FetchResult(False, url, target_url, host, 0, "", "", "", "", skipped_reason="robots_disallowed")

        headers: dict[str, str] = {
            "User-Agent": str(self.grid.get("user_agent")),
            "Accept": accept,
            "Accept-Encoding": "identity",
        }
        if host == "api.github.com":
            tok = self._get_github_token()
            if tok:
                headers["Authorization"] = f"Bearer {tok}"
                headers["X-GitHub-Api-Version"] = "2022-11-28"
        if extra_headers:
            headers.update(extra_headers)

        max_attempts = self.grid.get_int("max_retries_transient") + 1
        backoff_base = self.grid.get_int("retry_backoff_base_seconds")
        timeout_s = self.grid.get_int("http_timeout_seconds")
        max_bytes = self.grid.get_int("max_response_bytes")
        is_intel = host == urllib.parse.urlsplit(str(self.grid.get("intel_base_url"))).hostname

        last_err = ""
        last_status = 0
        for attempt in range(max_attempts):
            self._pace_host(host, is_intel_host=is_intel)
            req = urllib.request.Request(target_url, headers=headers)
            try:
                with urllib.request.urlopen(req, timeout=timeout_s) as resp:
                    status = int(resp.status)
                    final_url = str(resp.geturl() or target_url)
                    ctype = str(resp.headers.get("Content-Type") or "").lower()
                    raw_bytes = resp.read(max_bytes)
                    raw_text = raw_bytes.decode("utf-8", "replace")
                    if verify_checker_view and github_blob_to_raw(url):
                        path_tokens = " ".join(re.split(r"[/._-]+", urllib.parse.urlsplit(url).path))
                        plain = f"{path_tokens} {raw_text}".strip()
                    elif "html" in ctype:
                        plain = html_to_plain_text(raw_text)
                    else:
                        plain = raw_text
                    self.ledger.update_host_health(host, status, reset_errors=True)
                    return FetchResult(
                        ok=True,
                        url=url,
                        final_url=final_url,
                        host=host,
                        status=status,
                        content_type=ctype,
                        raw_text=raw_text,
                        plain_text=plain,
                        sha256=sha256_text(plain),
                    )
            except urllib.error.HTTPError as exc:
                last_status = int(exc.code)
                last_err = f"http_{last_status}"
                retry_after = exc.headers.get("Retry-After") if exc.headers else None
                if last_status == int(self._codes["too_many_requests"]):
                    cooldown_sec = float(self.grid.get_int("host_cooldown_minutes_on_429")) * float(self._units["minute"])
                    if retry_after and retry_after.isdigit():
                        cooldown_sec = max(cooldown_sec, float(int(retry_after)))
                    self.ledger.update_host_health(host, last_status, utc_epoch() + cooldown_sec, last_err)
                    return FetchResult(False, url, target_url, host, last_status, "", "", "", "", error=last_err)
                if last_status == int(self._codes["forbidden"]):
                    rl_rem = exc.headers.get("X-RateLimit-Remaining") if exc.headers else None
                    is_rate_limit = bool(retry_after) or (rl_rem is not None and str(rl_rem).strip() == "0")
                    cooldown_key = "host_cooldown_minutes_on_429" if is_rate_limit else "host_cooldown_minutes_on_403"
                    cooldown_sec = float(self.grid.get_int(cooldown_key)) * float(self._units["minute"])
                    if retry_after and retry_after.isdigit():
                        cooldown_sec = max(float(int(retry_after)), float(self._units["minute"]))
                    self.ledger.update_host_health(host, last_status, utc_epoch() + cooldown_sec, last_err)
                    return FetchResult(False, url, target_url, host, last_status, "", "", "", "", error=last_err)
                if last_status >= int(self._codes["server_error_min"]) and attempt + 1 < max_attempts:
                    time.sleep(backoff_base * (attempt + 1))
                    continue
                self.ledger.update_host_health(host, last_status, 0.0, last_err)
                return FetchResult(False, url, target_url, host, last_status, "", "", "", "", error=last_err)
            except Exception as exc:
                last_err = type(exc).__name__
                if attempt + 1 < max_attempts:
                    time.sleep(backoff_base * (attempt + 1))
                    continue
                self.ledger.update_host_health(host, last_status, 0.0, last_err)
                return FetchResult(False, url, target_url, host, last_status, "", "", "", "", error=last_err)
        return FetchResult(False, url, target_url, host, last_status, "", "", "", "", error=last_err)

    def fetch_json(
        self,
        url: str,
        use_github_auth: bool = False,
        respect_robots: bool = True,
    ) -> tuple[bool, Any, FetchResult]:
        res = self.fetch_url(
            url,
            accept="application/json",
            respect_robots=respect_robots,
            use_github_auth=use_github_auth,
        )
        if not res.ok:
            return False, None, res
        try:
            return True, json.loads(res.raw_text), res
        except Exception as exc:
            res.ok = False
            res.error = f"json_decode_{type(exc).__name__}"
            return False, None, res
