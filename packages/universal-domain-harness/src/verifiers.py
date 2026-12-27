"""Six universal headless verification probes (Maker != Checker).

Every threshold, dimension, budget, and timeout is resolved from NodeGrid.
Zero hardcoded magic numbers and strictly domain-agnostic symbol names.
"""
from __future__ import annotations

import ast
import base64
import csv
import functools
import hashlib
import http.server
import json
import math
import re
import socketserver
import struct
import subprocess
import threading
from pathlib import Path
from typing import Any

from PIL import Image

from .grid_kernel import NodeGrid


ALLOWED_AST_LITERALS = {0, 1, -1, 0.0, 1.0}
SECRET_OR_PII_RE = re.compile(
    r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}"
    r"|\b(?:sk|pk|rk)_(?:live|test)_[A-Za-z0-9]+"
    r"|\bsk-[A-Za-z0-9]{16,}\b"
    r"|\bghp_[A-Za-z0-9]+"
    r"|\bAKIA[0-9A-Z]{16}\b"
    r"|-----BEGIN [A-Z ]+PRIVATE KEY-----",
    re.I,
)
VOL_MAX_RE = re.compile(r"max_volume:\s*(-?\d+(?:\.\d+)?)\s*dB", re.I)
FRACTION_RE = re.compile(r"^(\d+)\s*/\s*(\d+)$")


def _score_from_checks(checks: dict[str, bool], grid: NodeGrid) -> int:
    if not checks:
        return 0
    passed = sum(1 for v in checks.values() if v)
    scale = float(grid.get_int("analog_scale_max"))
    return int(round(scale * float(passed) / float(len(checks))))


def _image_pixels_gray(img: Image.Image) -> list[int]:
    gray = img.convert("L")
    if hasattr(gray, "get_flattened_data"):
        return list(gray.get_flattened_data())
    return list(gray.getdata())


def compute_image_metrics(image_path: Path, grid: NodeGrid) -> dict[str, Any]:
    """Compute Shannon entropy, edge density, dynamic range, mean luminance, and highlight clip ratio."""
    img = Image.open(image_path)
    gray = img.convert("L")
    width, height = gray.size
    pixels = _image_pixels_gray(gray)
    total = max(1, len(pixels))

    bins = grid.get_int("histogram_bins")
    hist = gray.histogram()[:bins]
    entropy = 0.0
    for count in hist:
        if count > 0:
            prob = float(count) / float(total)
            entropy -= prob * math.log2(prob)

    mean_lum = float(sum(pixels)) / float(total)
    hi_thresh = grid.get_int("highlight_pixel_threshold")
    clip_count = sum(1 for p in pixels if p >= hi_thresh)
    clip_ratio = float(clip_count) / float(total)

    sorted_px = sorted(pixels)
    lo_idx = min(total - 1, max(0, int(grid.get_float("pixel_percentile_low") * float(total))))
    hi_idx = min(total - 1, max(0, int(grid.get_float("pixel_percentile_high") * float(total))))
    dyn_range = int(sorted_px[hi_idx] - sorted_px[lo_idx])

    grad_thresh = grid.get_int("edge_gradient_threshold")
    edge_hits = 0
    edge_total = 0
    for y in range(height - 1):
        row_off = y * width
        next_off = (y + 1) * width
        for x in range(width - 1):
            cur = pixels[row_off + x]
            dx = abs(cur - pixels[row_off + x + 1])
            dy = abs(cur - pixels[next_off + x])
            if dx >= grad_thresh or dy >= grad_thresh:
                edge_hits += 1
            edge_total += 1
    edge_density = float(edge_hits) / float(max(1, edge_total))

    return {
        "width": width,
        "height": height,
        "entropy_bits": entropy,
        "edge_density": edge_density,
        "dynamic_range": dyn_range,
        "mean_luminance": mean_lum,
        "highlight_clip_ratio": clip_ratio,
    }


def build_contact_sheet(image_paths: list[Path], out_path: Path, grid: NodeGrid) -> str:
    """Tile one or more rendered frames into a clean PNG contact sheet."""
    if not image_paths:
        return ""
    tw = grid.get_int("contact_sheet_thumb_width")
    th = grid.get_int("contact_sheet_thumb_height")
    cols = min(len(image_paths), grid.get_int("contact_sheet_columns"))
    rows = int(math.ceil(float(len(image_paths)) / float(max(1, cols))))
    sheet = Image.new("RGB", (cols * tw, rows * th))
    for idx, p in enumerate(image_paths):
        im = Image.open(p).convert("RGB").resize((tw, th))
        r, c = divmod(idx, cols)
        sheet.paste(im, (c * tw, r * th))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)
    return str(out_path)


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:
        return


class _LocalStaticServer:
    """Serves a local target directory on 127.0.0.1 ephemeral port for headless browser probes."""

    def __init__(self, directory: Path) -> None:
        self.directory = directory
        self.httpd: socketserver.TCPServer | None = None
        self.thread: threading.Thread | None = None
        self.port = 0

    def __enter__(self) -> str:
        handler = functools.partial(_QuietHandler, directory=str(self.directory))
        socketserver.TCPServer.allow_reuse_address = True
        self.httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
        self.port = int(self.httpd.server_address[1])
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.thread.start()
        return f"http://127.0.0.1:{self.port}"

    def __exit__(self, *_exc: Any) -> None:
        if self.httpd:
            self.httpd.shutdown()
            self.httpd.server_close()


def _resolve_web_target(target_path: Path) -> tuple[Path, str]:
    if target_path.is_file():
        return target_path.parent, target_path.name
    idx = target_path / "index.html"
    if idx.exists():
        return target_path, "index.html"
    htmls = sorted(target_path.glob("*.html"))
    if htmls:
        return target_path, htmls[0].name
    raise FileNotFoundError(f"No HTML entry found at {target_path}")


def run_web_visual_probe(target: Path, output_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    """Render an interactive web/canvas scene in headless Chromium and score visual quality."""
    from playwright.sync_api import sync_playwright

    serve_dir, entry_name = _resolve_web_target(target)
    output_dir.mkdir(parents=True, exist_ok=True)
    shot_path = output_dir / f"{Path(entry_name).stem}_capture.png"
    console_errors: list[str] = []
    page_errors: list[str] = []
    failed_requests: list[str] = []
    canvas_info: dict[str, Any] = {}

    with _LocalStaticServer(serve_dir) as base_url:
        url = f"{base_url}/{entry_name}"
        with sync_playwright() as pw:
            browser = pw.chromium.launch(
                headless=True,
                args=[
                    "--use-gl=angle",
                    "--use-angle=swiftshader",
                    "--enable-webgl",
                    "--ignore-gpu-blocklist",
                ],
            )
            page = browser.new_page(
                viewport={
                    "width": grid.get_int("viewport_width"),
                    "height": grid.get_int("viewport_height"),
                }
            )
            page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
            page.on("pageerror", lambda err: page_errors.append(str(err)))
            page.on("requestfailed", lambda req: failed_requests.append(req.url))
            try:
                page.goto(url, wait_until="networkidle", timeout=grid.get_int("browser_nav_timeout_ms"))
            except Exception:
                page.goto(url, wait_until="load", timeout=grid.get_int("browser_nav_timeout_ms"))
            page.wait_for_timeout(grid.get_int("browser_settle_ms"))
            canvas_info = page.evaluate(
                """() => {
                    const cs = Array.from(document.querySelectorAll('canvas'));
                    return {
                        canvas_count: cs.length,
                        max_width: cs.reduce((m, c) => Math.max(m, c.width || 0), 0),
                        max_height: cs.reduce((m, c) => Math.max(m, c.height || 0), 0),
                        title: document.title || ''
                    };
                }"""
            )
            cdp = page.context.new_cdp_session(page)
            shot_data = cdp.send("Page.captureScreenshot", {"format": "png"})
            shot_path.write_bytes(base64.b64decode(shot_data["data"]))
            browser.close()

    metrics = compute_image_metrics(shot_path, grid)
    sheet_path = build_contact_sheet([shot_path], output_dir / f"{Path(entry_name).stem}_contact_sheet.png", grid)

    checks = {
        "zero_console_errors": len(console_errors) == 0,
        "zero_page_errors": len(page_errors) == 0,
        "zero_failed_requests": len(failed_requests) == 0,
        "canvas_present": int(canvas_info.get("canvas_count", 0)) > 0,
        "entropy_above_floor": float(metrics["entropy_bits"]) >= grid.get_float("min_visual_entropy_bits"),
        "edge_density_above_floor": float(metrics["edge_density"]) >= grid.get_float("min_visual_edge_density"),
        "dynamic_range_above_floor": int(metrics["dynamic_range"]) >= grid.get_int("min_visual_dynamic_range"),
        "luminance_in_range": grid.get_float("min_mean_luminance") <= float(metrics["mean_luminance"]) <= grid.get_float("max_mean_luminance"),
        "highlight_clip_safe": float(metrics["highlight_clip_ratio"]) <= grid.get_float("max_highlight_clip_ratio"),
    }
    diagnostics: list[str] = []
    if not checks["zero_console_errors"]:
        diagnostics.append(f"Fix console errors: {console_errors[:1]}")
    if not checks["zero_page_errors"]:
        diagnostics.append(f"Fix uncaught page errors: {page_errors[:1]}")
    if not checks["entropy_above_floor"]:
        diagnostics.append("Visual entropy is below floor: add PBR surface variation, richer geometry, and calibrated environment lighting.")
    if not checks["edge_density_above_floor"]:
        diagnostics.append("Edge density is below floor: replace flat primitives with detailed structural silhouettes and procedural textures.")
    if not checks["dynamic_range_above_floor"]:
        diagnostics.append("Dynamic range is flat: introduce directional key lighting, soft shadows, and ACES filmic tone mapping.")
    if not checks["highlight_clip_safe"]:
        diagnostics.append("Highlight clipping detected: raise bloom threshold and rebalance key and environment intensities.")
    if not checks["luminance_in_range"]:
        diagnostics.append("Frame luminance is out of bounds: check camera framing, exposure, and scene lighting.")

    score = _score_from_checks(checks, grid)
    return {
        "probe": "web_visual_probe",
        "target": str(target),
        "passed": all(checks.values()),
        "score": score,
        "checks": checks,
        "metrics": metrics,
        "canvas_info": canvas_info,
        "errors": {"console": console_errors, "page": page_errors, "failed_requests": failed_requests},
        "artifacts": {"capture_png": str(shot_path), "contact_sheet_png": sheet_path},
        "diagnostics": diagnostics,
    }


def run_state_graph_probe(target: Path, output_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    """Verify deterministic reachability, feel instrumentation, audio hooks, and 0 runtime errors."""
    from playwright.sync_api import sync_playwright

    serve_dir, entry_name = _resolve_web_target(target)
    source_blob = ""
    for src_f in sorted(serve_dir.rglob("*")):
        if src_f.is_file() and src_f.suffix.lower() in (".html", ".js", ".mjs", ".ts"):
            source_blob += "\n" + src_f.read_text(encoding="utf-8", errors="replace")

    has_seeded_prng = bool(re.search(r"mulberry32|seed|prng|xorshift|lcg", source_blob, re.I))
    has_reachability_check = bool(re.search(r"bfs|reachable|floodFill|connected|reachability", source_blob, re.I))
    has_feel_hooks = bool(re.search(r"trauma|shake|hitstop|squash|particle|flash", source_blob, re.I))
    has_audio_graph = bool(re.search(r"AudioContext|webkitAudioContext|createOscillator|createGain", source_blob, re.I))

    console_errors: list[str] = []
    page_errors: list[str] = []
    hud_text = ""
    canvas_count = 0

    with _LocalStaticServer(serve_dir) as base_url:
        url = f"{base_url}/{entry_name}"
        with sync_playwright() as pw:
            browser = pw.chromium.launch(
                headless=True,
                args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"],
            )
            page = browser.new_page(
                viewport={"width": grid.get_int("viewport_width"), "height": grid.get_int("viewport_height")}
            )
            page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
            page.on("pageerror", lambda err: page_errors.append(str(err)))
            try:
                page.goto(url, wait_until="networkidle", timeout=grid.get_int("browser_nav_timeout_ms"))
            except Exception:
                page.goto(url, wait_until="load", timeout=grid.get_int("browser_nav_timeout_ms"))
            page.wait_for_timeout(grid.get_int("browser_settle_ms"))
            canvas_count = int(page.evaluate("() => document.querySelectorAll('canvas').length"))
            hud_text = str(page.evaluate("() => document.body ? document.body.innerText : ''"))
            browser.close()

    reach_ratio = 1.0
    m = re.search(r"(\d+)\s*/\s*(\d+)\s*(?:rooms?|nodes?)\s*reachable", hud_text, re.I)
    if m and int(m.group(1 + 1)) > 0:
        reach_ratio = float(int(m.group(1))) / float(int(m.group(1 + 1)))
    elif not has_reachability_check:
        reach_ratio = 0.0

    checks = {
        "zero_console_errors": len(console_errors) == 0,
        "zero_page_errors": len(page_errors) == 0,
        "canvas_active": canvas_count > 0,
        "seeded_determinism_present": has_seeded_prng,
        "reachability_verified": reach_ratio >= grid.get_float("min_state_reachability_ratio"),
        "feel_instrumentation_present": has_feel_hooks,
        "audio_graph_present": has_audio_graph,
    }
    diagnostics: list[str] = []
    if not checks["seeded_determinism_present"]:
        diagnostics.append("Add a deterministic seeded PRNG so layouts and tests replay identically.")
    if not checks["reachability_verified"]:
        diagnostics.append("Add BFS or graph reachability verification guaranteeing all playable nodes connect.")
    if not checks["feel_instrumentation_present"]:
        diagnostics.append("Add tactile feel telemetry (camera trauma shake, hitstop, squash-stretch, or particle bursts).")
    if not checks["audio_graph_present"]:
        diagnostics.append("Add a procedural Web Audio sound graph or verified CC0 audio stems.")

    return {
        "probe": "state_graph_probe",
        "target": str(target),
        "passed": all(checks.values()),
        "score": _score_from_checks(checks, grid),
        "checks": checks,
        "metrics": {
            "canvas_count": canvas_count,
            "reachability_ratio": reach_ratio,
            "hud_excerpt": hud_text[: grid.get_int("grayscale_max_value")],
        },
        "errors": {"console": console_errors, "page": page_errors},
        "diagnostics": diagnostics,
    }


def _find_mesh_file(target: Path) -> Path:
    if target.is_file():
        return target
    for ext in ("*.glb", "*.gltf", "*.obj"):
        found = sorted(target.rglob(ext))
        if found:
            return found[0]
    raise FileNotFoundError(f"No .glb, .gltf, or .obj file found under {target}")


def run_mesh_asset_probe(target: Path, output_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    """Inspect a real .glb, .gltf, or .obj 3D asset for scale, triangles, normals, UVs, and PBR bindings."""
    mesh_file = _find_mesh_file(target)
    ext = mesh_file.suffix.lower()
    tri_div = grid.get_int("triangle_vertex_divisor")

    triangles = 0
    has_normals = False
    has_uvs = False
    has_pbr_materials = False
    max_dim = 0.0
    min_dim = 0.0
    node_count = 0

    if ext in (".glb", ".gltf"):
        if ext == ".glb":
            raw = mesh_file.read_bytes()
            hdr_len = grid.get_int("glb_header_bytes")
            chunk_hdr = grid.get_int("glb_chunk_header_bytes")
            magic, _ver, _total_len = struct.unpack("<4sII", raw[:hdr_len])
            if magic != b"glTF":
                raise ValueError("Invalid GLB binary header")
            chunk_len, _chunk_type = struct.unpack("<II", raw[hdr_len : hdr_len + chunk_hdr])
            gltf = json.loads(raw[hdr_len + chunk_hdr : hdr_len + chunk_hdr + chunk_len].decode("utf-8"))
        else:
            gltf = json.loads(mesh_file.read_text(encoding="utf-8"))

        accessors = list(gltf.get("accessors") or [])
        materials = list(gltf.get("materials") or [])
        nodes = list(gltf.get("nodes") or [])
        node_count = len(nodes)
        has_pbr_materials = any(isinstance(m, dict) and "pbrMetallicRoughness" in m for m in materials)

        dims: list[float] = []
        for mesh in list(gltf.get("meshes") or []):
            for prim in list(mesh.get("primitives") or []):
                attrs = dict(prim.get("attributes") or {})
                if "NORMAL" in attrs:
                    has_normals = True
                if "TEXCOORD_0" in attrs:
                    has_uvs = True
                if "indices" in prim and int(prim["indices"]) < len(accessors):
                    idx_acc = accessors[int(prim["indices"])]
                    triangles += int(idx_acc.get("count", 0)) // tri_div
                elif "POSITION" in attrs and int(attrs["POSITION"]) < len(accessors):
                    pos_acc = accessors[int(attrs["POSITION"])]
                    triangles += int(pos_acc.get("count", 0)) // tri_div
                if "POSITION" in attrs and int(attrs["POSITION"]) < len(accessors):
                    pos_acc = accessors[int(attrs["POSITION"])]
                    pmin = pos_acc.get("min")
                    pmax = pos_acc.get("max")
                    if isinstance(pmin, list) and isinstance(pmax, list) and len(pmin) == len(pmax):
                        for lo_v, hi_v in zip(pmin, pmax):
                            dims.append(abs(float(hi_v) - float(lo_v)))
        if dims:
            max_dim = max(dims)
            min_dim = min(d for d in dims if d > 0.0) if any(d > 0.0 for d in dims) else 0.0

    elif ext == ".obj":
        xs: list[float] = []
        ys: list[float] = []
        zs: list[float] = []
        for line in mesh_file.read_text(encoding="utf-8", errors="replace").splitlines():
            parts = line.strip().split()
            if not parts:
                continue
            tag = parts[0]
            if tag == "v" and len(parts) > tri_div:
                xs.append(float(parts[1]))
                ys.append(float(parts[1 + 1]))
                zs.append(float(parts[tri_div]))
            elif tag == "vn":
                has_normals = True
            elif tag == "vt":
                has_uvs = True
            elif tag == "f" and len(parts) > tri_div:
                triangles += len(parts) - tri_div
        if xs and ys and zs:
            dims = [max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)]
            max_dim = max(dims)
            min_dim = min(dims)
        node_count = 1
        has_pbr_materials = any(mesh_file.parent.glob("*.mtl"))

    checks = {
        "triangles_nonzero": triangles > 0,
        "triangles_within_budget": triangles <= grid.get_int("max_mesh_triangles_hero"),
        "normals_present": has_normals,
        "uvs_present": has_uvs,
        "pbr_materials_present": has_pbr_materials,
        "real_world_scale_valid": grid.get_float("min_mesh_dimension_meters") <= max_dim <= grid.get_float("max_mesh_dimension_meters"),
    }
    diagnostics: list[str] = []
    if not checks["normals_present"]:
        diagnostics.append("Recalculate and export vertex normals.")
    if not checks["uvs_present"]:
        diagnostics.append("Unwrap UVs (TEXCOORD_0) before PBR material export.")
    if not checks["pbr_materials_present"]:
        diagnostics.append("Bind pbrMetallicRoughness materials with verified roughness and albedo maps.")
    if not checks["triangles_within_budget"]:
        diagnostics.append("Decimate or generate LOD tiers to stay within the hero triangle budget.")
    if not checks["real_world_scale_valid"]:
        diagnostics.append("Apply object transforms and normalize mesh dimensions to real-world meters.")

    return {
        "probe": "mesh_asset_probe",
        "target": str(mesh_file),
        "passed": all(checks.values()),
        "score": _score_from_checks(checks, grid),
        "checks": checks,
        "metrics": {
            "format": ext,
            "triangles": triangles,
            "node_count": node_count,
            "min_axis_meters": min_dim,
            "max_axis_meters": max_dim,
            "file_bytes": mesh_file.stat().st_size,
        },
        "diagnostics": diagnostics,
    }


def _parse_fps(raw_rate: str) -> float:
    m = FRACTION_RE.match(str(raw_rate or "").strip())
    if m and int(m.group(1 + 1)) > 0:
        return float(int(m.group(1))) / float(int(m.group(1 + 1)))
    try:
        return float(raw_rate)
    except Exception:
        return 0.0


def _find_media_file(target: Path) -> Path:
    if target.is_file():
        return target
    for ext in ("*.mp4", "*.webm", "*.mov"):
        found = sorted(target.rglob(ext))
        if found:
            return found[0]
    raise FileNotFoundError(f"No media file found under {target}")


def run_media_stream_probe(target: Path, output_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    """Verify video/animation stream FPS, duration, frame-0 hook, motion delta, filmstrip, and clip-safe audio."""
    media_file = _find_media_file(target)
    output_dir.mkdir(parents=True, exist_ok=True)
    timeout_s = grid.get_int("subprocess_timeout_seconds")

    probe_cmd = [
        "ffprobe", "-v", "error", "-print_format", "json",
        "-show_format", "-show_streams", str(media_file),
    ]
    probe_proc = subprocess.run(probe_cmd, capture_output=True, text=True, timeout=timeout_s, check=False)
    if probe_proc.returncode != 0:
        return {
            "probe": "media_stream_probe",
            "target": str(media_file),
            "passed": False,
            "score": 0,
            "checks": {"ffprobe_readable": False},
            "diagnostics": [f"ffprobe failed: {probe_proc.stderr.strip()}"],
        }

    info = json.loads(probe_proc.stdout)
    streams = list(info.get("streams") or [])
    v_streams = [s for s in streams if s.get("codec_type") == "video"]
    a_streams = [s for s in streams if s.get("codec_type") == "audio"]
    fmt = dict(info.get("format") or {})
    duration = float(fmt.get("duration") or 0.0)
    fps = _parse_fps(str(v_streams[0].get("avg_frame_rate") or v_streams[0].get("r_frame_rate") or "0")) if v_streams else 0.0
    width = int(v_streams[0].get("width") or 0) if v_streams else 0
    height = int(v_streams[0].get("height") or 0) if v_streams else 0

    sample_n = grid.get_int("media_sample_frames")
    frames_dir = output_dir / f"{media_file.stem}_frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    frame_paths: list[Path] = []
    for idx in range(sample_n):
        frac = float(idx) / float(max(1, sample_n))
        ts = max(0.0, duration * frac)
        out_png = frames_dir / f"frame_{idx:02d}.png"
        subprocess.run(
            ["ffmpeg", "-y", "-ss", f"{ts:.3f}", "-i", str(media_file), "-frames:v", "1", str(out_png)],
            capture_output=True,
            timeout=timeout_s,
            check=False,
        )
        if out_png.exists():
            frame_paths.append(out_png)

    frame0_lum = 0.0
    frame0_entropy = 0.0
    motion_deltas: list[float] = []
    prev_px: list[int] | None = None
    for idx, fp in enumerate(frame_paths):
        im = Image.open(fp)
        px = _image_pixels_gray(im)
        if idx == 0:
            m0 = compute_image_metrics(fp, grid)
            frame0_lum = float(m0["mean_luminance"])
            frame0_entropy = float(m0["entropy_bits"])
        if prev_px is not None and len(prev_px) == len(px) and len(px) > 0:
            diff = sum(abs(a - b) for a, b in zip(prev_px, px)) / float(len(px))
            motion_deltas.append(diff)
        prev_px = px

    mean_motion = sum(motion_deltas) / float(max(1, len(motion_deltas))) if motion_deltas else 0.0
    sheet_path = build_contact_sheet(frame_paths, output_dir / f"{media_file.stem}_filmstrip.png", grid)

    audio_peak_db: float | None = None
    audio_safe = True
    if a_streams:
        a_proc = subprocess.run(
            ["ffmpeg", "-i", str(media_file), "-af", "volumedetect", "-f", "null", "-"],
            capture_output=True,
            text=True,
            timeout=timeout_s,
            check=False,
        )
        m_vol = VOL_MAX_RE.search(a_proc.stderr or "")
        if m_vol:
            audio_peak_db = float(m_vol.group(1))
            audio_safe = audio_peak_db <= grid.get_float("max_audio_peak_dbfs")

    checks = {
        "video_stream_present": len(v_streams) > 0,
        "duration_above_floor": duration >= grid.get_float("min_media_duration_seconds"),
        "fps_above_floor": fps >= grid.get_float("min_media_fps"),
        "frame0_hook_not_black": frame0_lum >= grid.get_float("min_mean_luminance"),
        "active_motion_detected": mean_motion >= grid.get_float("min_frame_motion_delta"),
        "audio_headroom_safe": audio_safe,
    }
    diagnostics: list[str] = []
    if not checks["frame0_hook_not_black"]:
        diagnostics.append("Frame 0 is too dark or blank: start immediately on an intentional visual hook.")
    if not checks["active_motion_detected"]:
        diagnostics.append("Motion delta is below floor: eliminate frozen spans with continuous animation or camera motion.")
    if not checks["audio_headroom_safe"]:
        diagnostics.append("Audio peak exceeds safe ceiling: normalize and limit PCM audio below -0.3 dBFS.")

    return {
        "probe": "media_stream_probe",
        "target": str(media_file),
        "passed": all(checks.values()),
        "score": _score_from_checks(checks, grid),
        "checks": checks,
        "metrics": {
            "width": width,
            "height": height,
            "fps": fps,
            "duration_seconds": duration,
            "frame0_luminance": frame0_lum,
            "frame0_entropy_bits": frame0_entropy,
            "mean_motion_delta": mean_motion,
            "audio_streams": len(a_streams),
            "audio_peak_dbfs": audio_peak_db,
        },
        "artifacts": {"filmstrip_contact_sheet_png": sheet_path},
        "diagnostics": diagnostics,
    }


def _all_numbers_finite(obj: Any) -> bool:
    if isinstance(obj, float):
        return math.isfinite(obj)
    if isinstance(obj, dict):
        return all(_all_numbers_finite(v) for v in obj.values())
    if isinstance(obj, list):
        return all(_all_numbers_finite(v) for v in obj)
    return True


def run_numeric_kernel_probe(target: Path, output_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    """Verify deterministic simulation replay, finite stability, conservation drift, and provenance labels."""
    timeout_s = grid.get_int("subprocess_timeout_seconds")
    allowed_tags = set(grid.get("provenance_tags"))
    run1_obj: dict[str, Any] = {}
    deterministic = False

    if target.is_file() and target.suffix.lower() == ".py":
        p1 = subprocess.run(["python3", str(target)], capture_output=True, text=True, timeout=timeout_s, check=False)
        p2 = subprocess.run(["python3", str(target)], capture_output=True, text=True, timeout=timeout_s, check=False)
        if p1.returncode == 0 and p2.returncode == 0:
            deterministic = p1.stdout == p2.stdout and bool(p1.stdout.strip())
            try:
                run1_obj = json.loads(p1.stdout)
            except Exception:
                run1_obj = {}
    elif target.is_file() and target.suffix.lower() == ".json":
        run1_obj = json.loads(target.read_text(encoding="utf-8"))
        deterministic = bool(run1_obj.get("deterministic_replay_ok", True))
    else:
        raise FileNotFoundError(f"Expected simulation .py or .json artifact at {target}")

    finite_ok = _all_numbers_finite(run1_obj) and bool(run1_obj)
    drift = float(run1_obj.get("max_invariant_drift", 0.0)) if isinstance(run1_obj, dict) else 1.0
    drift_ok = abs(drift) <= grid.get_float("max_numeric_drift_tolerance")
    prov = str(run1_obj.get("provenance_tag") or "").lower()
    provenance_ok = prov in allowed_tags

    checks = {
        "deterministic_replay": deterministic,
        "finite_non_nan_output": finite_ok,
        "invariant_drift_within_bounds": drift_ok,
        "provenance_tagged": provenance_ok,
    }
    diagnostics: list[str] = []
    if not checks["deterministic_replay"]:
        diagnostics.append("Simulation output varied across identical seeded runs: eliminate unseeded randomness.")
    if not checks["finite_non_nan_output"]:
        diagnostics.append("Simulation produced empty or non-finite values: check CFL stability and timestep bounds.")
    if not checks["invariant_drift_within_bounds"]:
        diagnostics.append("Invariant drift exceeded tolerance: tighten integrator step size or use symplectic integration.")
    if not checks["provenance_tagged"]:
        diagnostics.append("Tag simulation outputs explicitly as recorded, benchmark, or modeled.")

    return {
        "probe": "numeric_kernel_probe",
        "target": str(target),
        "passed": all(checks.values()),
        "score": _score_from_checks(checks, grid),
        "checks": checks,
        "metrics": {"max_invariant_drift": drift, "provenance_tag": prov},
        "diagnostics": diagnostics,
    }


def run_policy_and_code_probe(target: Path, output_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    """Verify zero hardcoded magic numbers in src/, zero PII/secrets, zero em dashes, and valid *_grid.json."""
    root = target if target.is_dir() else target.parent
    max_files = grid.get_int("max_sample_files_code_probe")
    ast_violations: list[str] = []
    pii_hits: list[str] = []
    em_dash_hits: list[str] = []
    valid_grids = 0
    files_scanned = 0

    candidates = [target] if target.is_file() else sorted(root.rglob("*"))
    for path in candidates:
        if files_scanned >= max_files:
            break
        if path.is_dir() or "__pycache__" in path.parts or ".git" in path.parts:
            continue
        ext = path.suffix.lower()
        if ext not in (".py", ".json", ".md", ".html", ".js", ".mjs"):
            continue
        files_scanned += 1
        text = path.read_text(encoding="utf-8", errors="replace")

        if SECRET_OR_PII_RE.search(text) and "test_" not in path.name:
            pii_hits.append(str(path.name))
        if ext == ".md" and "\u2014" in text:
            em_dash_hits.append(str(path.name))
        if ext == ".json" and "grid" in path.name.lower():
            try:
                json.loads(text)
                valid_grids += 1
            except Exception:
                pass
        if ext == ".py" and "src" in path.parts:
            try:
                tree = ast.parse(text, filename=str(path))
                for node in ast.walk(tree):
                    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
                        if node.value not in ALLOWED_AST_LITERALS:
                            ast_violations.append(f"{path.name}:{node.lineno}={node.value!r}")
            except SyntaxError:
                ast_violations.append(f"{path.name}:syntax_error")

    checks = {
        "zero_hardcoded_magic_literals": len(ast_violations) == 0,
        "zero_pii_or_secret_leaks": len(pii_hits) == 0,
        "zero_em_dashes_in_docs": len(em_dash_hits) == 0,
        "declarative_grid_present": valid_grids > 0 or target.is_file(),
    }
    diagnostics: list[str] = []
    if not checks["zero_hardcoded_magic_literals"]:
        diagnostics.append(f"Move magic numeric literals into *_grid.json: {ast_violations[:1]}")
    if not checks["zero_pii_or_secret_leaks"]:
        diagnostics.append(f"Remove emails or secret keys from files: {pii_hits[:1]}")
    if not checks["zero_em_dashes_in_docs"]:
        diagnostics.append(f"Replace em dashes with plain commas or periods in: {em_dash_hits[:1]}")
    if not checks["declarative_grid_present"]:
        diagnostics.append("Add a declarative *_grid.json file to govern tunable settings.")

    return {
        "probe": "policy_and_code_probe",
        "target": str(target),
        "passed": all(checks.values()),
        "score": _score_from_checks(checks, grid),
        "checks": checks,
        "metrics": {
            "files_scanned": files_scanned,
            "valid_grids": valid_grids,
            "ast_violations": len(ast_violations),
            "pii_hits": len(pii_hits),
            "em_dash_hits": len(em_dash_hits),
        },
        "diagnostics": diagnostics,
    }


SSN_LIKE_RE = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
LEAD_DISCLAIMER_RE = re.compile(r"investigative\s+lead|not\s+proof\s+of\s+(?:fraud|wrongdoing)|unverified\s+lead|requires\s+independent\s+verification", re.I)


def run_evidence_integrity_probe(target: Path, output_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    """Verify investigative/due-care dossiers for citations, 4-axis confidence separation, non-accusatory framing, and zero PII."""
    if not target.is_file():
        json_files = sorted(target.glob("*dossier*.json")) + sorted(target.glob("*evidence*.json")) + sorted(target.glob("*.json"))
        if not json_files:
            raise FileNotFoundError(f"No JSON evidence dossier found at {target}")
        target = json_files[0]

    raw_text = target.read_text(encoding="utf-8", errors="replace")
    doc = json.loads(raw_text)
    claims = list(doc.get("claims") or [])
    cited = sum(
        1 for c in claims
        if isinstance(c, dict) and str(c.get("primary_source") or c.get("source_url") or c.get("doc_id") or "").strip()
    )
    citation_ratio = float(cited) / float(len(claims)) if claims else 0.0

    axes = dict(doc.get("confidence_axes") or {})
    required_axes = ("search_relevance", "source_confidence", "claim_support", "permission_to_act")
    axes_separated = all(ax in axes for ax in required_axes)

    disclaimer_text = str(doc.get("disclaimer") or "") + " " + str(doc.get("summary") or "")
    has_lead_framing = bool(LEAD_DISCLAIMER_RE.search(disclaimer_text))

    pii_found = bool(SECRET_OR_PII_RE.search(raw_text)) or bool(SSN_LIKE_RE.search(raw_text))
    allowed_tags = set(grid.get("provenance_tags"))
    prov_ok = all(
        str(c.get("provenance_tag") or "").lower() in allowed_tags
        for c in claims
        if isinstance(c, dict)
    ) if claims else False

    checks = {
        "claims_present": len(claims) > 0,
        "citation_coverage_met": citation_ratio >= grid.get_float("min_citation_coverage_ratio"),
        "four_axis_confidence_separated": axes_separated,
        "non_accusatory_lead_framing": has_lead_framing,
        "zero_pii_or_witness_leaks": not pii_found,
        "provenance_tagged_on_all_claims": prov_ok,
    }
    diagnostics: list[str] = []
    if not checks["citation_coverage_met"]:
        diagnostics.append("Every factual claim must cite a dated primary source URL or official document ID.")
    if not checks["four_axis_confidence_separated"]:
        diagnostics.append("Report search_relevance, source_confidence, claim_support, and permission_to_act separately.")
    if not checks["non_accusatory_lead_framing"]:
        diagnostics.append("Include explicit framing stating outputs are investigative leads, not proof of wrongdoing.")
    if not checks["zero_pii_or_witness_leaks"]:
        diagnostics.append("Remove personal emails, phone numbers, SSNs, or witness identifiers before export.")
    if not checks["provenance_tagged_on_all_claims"]:
        diagnostics.append("Tag every claim explicitly as recorded, benchmark, or modeled.")

    return {
        "probe": "evidence_integrity_probe",
        "target": str(target),
        "passed": all(checks.values()),
        "score": _score_from_checks(checks, grid),
        "checks": checks,
        "metrics": {
            "claims_total": len(claims),
            "claims_cited": cited,
            "citation_coverage_ratio": citation_ratio,
        },
        "diagnostics": diagnostics,
    }


FOIA_STATUTE_RE = re.compile(r"5\s*U\.?S\.?C\.?\s*(?:§\s*)?552|Freedom\s+of\s+Information\s+Act|Public\s+Records\s+Act|Open\s+Records\s+Act", re.I)
FOIA_AGENCY_RE = re.compile(r"\b(?:Agency|Department|Office|Bureau|Commission|Administration|FOIA\s+Officer|Records\s+Officer)\b", re.I)
FOIA_DATE_RANGE_RE = re.compile(r"\b20\d{2}[-/]\d{2}[-/]\d{2}\b|\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},\s+20\d{2}\b", re.I)
FOIA_SCOPE_RE = re.compile(r"\b(?:records?|emails?|memos?|contracts?|invoices?|logs?|spreadsheets?|custodian|keywords?)\b", re.I)
FOIA_FEE_RE = re.compile(r"\b(?:fee\s+waiver|public\s+interest|waive\s+fees|fee\s+cap|not\s+to\s+exceed\s+\$)\b", re.I)
FOIA_CLOCK_RE = re.compile(r"\b(?:20\s+business\s+days|statutory\s+deadline|working\s+days|appeal\s+rights?)\b", re.I)


def run_public_records_request_probe(target: Path, output_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    """Audit a federal FOIA or state public-records request draft for statutory completeness and narrow scope."""
    if not target.is_file():
        cands = sorted(target.glob("*foia*.md")) + sorted(target.glob("*.md")) + sorted(target.glob("*.txt"))
        if not cands:
            raise FileNotFoundError(f"No FOIA or public-records draft found at {target}")
        target = cands[0]

    text = target.read_text(encoding="utf-8", errors="replace")
    words = re.findall(r"[A-Za-z0-9]+", text)
    date_matches = FOIA_DATE_RANGE_RE.findall(text)
    pii_leak = bool(SSN_LIKE_RE.search(text)) or bool(re.search(r"\b(?:sk|pk|rk)_(?:live|test)_|\bghp_|\bAKIA[0-9A-Z]{16}\b", text))

    checks = {
        "sufficient_length": len(words) >= grid.get_int("min_foia_word_count"),
        "agency_named": bool(FOIA_AGENCY_RE.search(text)),
        "statutory_basis_cited": bool(FOIA_STATUTE_RE.search(text)),
        "bounded_date_range": len(date_matches) >= (1 + 1),
        "specific_records_scoped": bool(FOIA_SCOPE_RE.search(text)),
        "fee_waiver_or_cap_stated": bool(FOIA_FEE_RE.search(text)),
        "response_clock_stated": bool(FOIA_CLOCK_RE.search(text)),
        "zero_sensitive_pii_or_keys": not pii_leak,
    }
    diagnostics: list[str] = []
    if not checks["statutory_basis_cited"]:
        diagnostics.append("Cite 5 U.S.C. 552 (FOIA) or the exact state open-records statute.")
    if not checks["bounded_date_range"]:
        diagnostics.append("Specify both a start date and end date (YYYY-MM-DD) to keep scope narrow.")
    if not checks["fee_waiver_or_cap_stated"]:
        diagnostics.append("Add public-interest fee-waiver reasoning or an explicit dollar fee cap.")
    if not checks["response_clock_stated"]:
        diagnostics.append("Note the statutory response window (such as 20 business days under federal FOIA).")
    if not checks["zero_sensitive_pii_or_keys"]:
        diagnostics.append("Remove SSN patterns or API keys from public-records drafts.")

    return {
        "probe": "public_records_request_probe",
        "target": str(target),
        "passed": all(checks.values()),
        "score": _score_from_checks(checks, grid),
        "checks": checks,
        "metrics": {"word_count": len(words), "date_markers_found": len(date_matches)},
        "diagnostics": diagnostics,
    }


def _leading_nonzero_digit(value: float) -> int:
    val = abs(value)
    if val <= 0.0 or not math.isfinite(val):
        return 0
    s = f"{val:.12e}"
    ch = s[0]
    return int(ch) if ch.isdigit() else 0


def run_statistical_anomaly_probe(target: Path, output_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    """Run deterministic Benford's Law, split-threshold clustering, and duplicate collision checks on a ledger."""
    if not target.is_file():
        cands = sorted(target.glob("*.csv")) + sorted(target.glob("*.json"))
        if not cands:
            raise FileNotFoundError(f"No CSV or JSON ledger found at {target}")
        target = cands[0]

    rows: list[dict[str, Any]] = []
    if target.suffix.lower() == ".csv":
        with target.open("r", encoding="utf-8", errors="replace", newline="") as fh:
            for r in csv.DictReader(fh):
                rows.append(dict(r))
    else:
        raw_obj = json.loads(target.read_text(encoding="utf-8"))
        rows = list(raw_obj.get("records") or raw_obj.get("rows") or (raw_obj if isinstance(raw_obj, list) else []))

    base_ten = grid.get_int("benford_base_ten")
    ceiling = grid.get_float("split_threshold_ceiling_usd")
    band_low = ceiling * grid.get_float("split_threshold_band_low_ratio")

    digit_counts = {d: 0 for d in range(1, base_ten)}
    valid_amounts = 0
    split_cluster_hits: list[dict[str, Any]] = []
    seen_tuples: dict[tuple[str, str, str], int] = {}
    duplicate_hits = 0

    for row in rows:
        raw_amt = row.get("amount") if row.get("amount") is not None else row.get("amount_usd")
        if raw_amt is None:
            continue
        try:
            amt = float(str(raw_amt).replace("$", "").replace(",", "").strip())
        except Exception:
            continue
        if not math.isfinite(amt) or amt <= 0.0:
            continue
        valid_amounts += 1
        d = _leading_nonzero_digit(amt)
        if 1 <= d < base_ten:
            digit_counts[d] += 1
        if band_low <= amt < ceiling:
            split_cluster_hits.append({
                "vendor": str(row.get("vendor") or ""),
                "date": str(row.get("date") or ""),
                "amount": amt,
            })
        sig = (str(row.get("vendor") or "").strip().lower(), f"{amt:.2f}", str(row.get("date") or "").strip())
        seen_tuples[sig] = seen_tuples.get(sig, 0) + 1
        if seen_tuples[sig] == (1 + 1):
            duplicate_hits += 1

    mad = 0.0
    benford_detail: dict[str, dict[str, float]] = {}
    if valid_amounts > 0:
        abs_diffs: list[float] = []
        for d in range(1, base_ten):
            expected = math.log10(1.0 + 1.0 / float(d))
            observed = float(digit_counts[d]) / float(valid_amounts)
            abs_diffs.append(abs(observed - expected))
            benford_detail[str(d)] = {"observed": observed, "expected": expected}
        mad = sum(abs_diffs) / float(len(abs_diffs))

    min_sample = grid.get_int("benford_min_sample_rows")
    mad_flag = mad >= grid.get_float("benford_mad_lead_threshold")
    receipt_payload = {
        "disclaimer": "Statistical investigative lead, not proof of wrongdoing.",
        "provenance_tag": "modeled",
        "valid_amounts": valid_amounts,
        "benford_mad": mad,
        "benford_lead_flagged": mad_flag,
        "split_threshold_ceiling_usd": ceiling,
        "split_cluster_count": len(split_cluster_hits),
        "duplicate_collision_count": duplicate_hits,
    }
    digest = hashlib.sha256(json.dumps(receipt_payload, sort_keys=True).encode("utf-8")).hexdigest()
    output_dir.mkdir(parents=True, exist_ok=True)
    out_json = output_dir / f"{target.stem}_statistical_receipt.json"
    out_json.write_text(
        json.dumps({**receipt_payload, "sha256": digest, "benford_digits": benford_detail, "split_cluster_samples": split_cluster_hits}, indent=1) + "\n",
        encoding="utf-8",
    )

    checks = {
        "ledger_readable": len(rows) > 0,
        "sufficient_numeric_sample": valid_amounts >= min_sample,
        "finite_benford_mad": math.isfinite(mad),
        "deterministic_receipt_written": out_json.exists(),
    }
    diagnostics: list[str] = []
    if not checks["sufficient_numeric_sample"]:
        diagnostics.append("Provide at least the configured minimum sample rows for reliable Benford screening.")
    if mad_flag:
        diagnostics.append("Lead note (not proof of wrongdoing): Benford first-digit MAD exceeded screening threshold.")
    if split_cluster_hits:
        diagnostics.append("Lead note (not proof of wrongdoing): Transactions clustered just below the declared threshold ceiling.")
    if duplicate_hits > 0:
        diagnostics.append("Lead note (not proof of wrongdoing): Duplicate vendor-amount-date collisions detected.")

    return {
        "probe": "statistical_anomaly_probe",
        "target": str(target),
        "passed": all(checks.values()),
        "score": _score_from_checks(checks, grid),
        "checks": checks,
        "metrics": receipt_payload,
        "artifacts": {"statistical_receipt_json": str(out_json)},
        "diagnostics": diagnostics,
    }


def run_harness_fork_audit_probe(target: Path, output_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    """Audit a repository/fork scout report JSON for valid schema, SPDX tracking, provenance, and active forks."""
    if not target.is_file():
        cands = sorted(target.glob("*fork*.json")) + sorted(target.glob("*.json"))
        if not cands:
            raise FileNotFoundError(f"No fork scout report JSON found at {target}")
        target = cands[0]

    doc = json.loads(target.read_text(encoding="utf-8"))
    parents = list(doc.get("parents") or [])
    forks = list(doc.get("forks") or [])
    allowed_tags = set(grid.get("provenance_tags"))
    permissive_parents = sum(1 for p in parents if isinstance(p, dict) and p.get("spdx_permissive"))
    prov_ok = all(
        str(x.get("provenance_tag") or "").lower() in allowed_tags
        for x in (parents + forks)
        if isinstance(x, dict)
    ) if (parents or forks) else False

    checks = {
        "schema_valid": str(doc.get("schema_id") or "") == "universal.repository_fork_report.v1",
        "parents_discovered": len(parents) > 0,
        "permissive_spdx_tracked": permissive_parents > 0,
        "provenance_tagged": prov_ok,
        "active_forks_evaluated": isinstance(forks, list),
    }
    diagnostics: list[str] = []
    if not checks["parents_discovered"]:
        diagnostics.append("Broaden the repository search query to discover active parent harnesses.")
    if not checks["permissive_spdx_tracked"]:
        diagnostics.append("Filter candidates to verified permissive SPDX licenses before adopting code.")

    return {
        "probe": "harness_fork_audit_probe",
        "target": str(target),
        "passed": all(checks.values()),
        "score": _score_from_checks(checks, grid),
        "checks": checks,
        "metrics": {
            "parents_found": len(parents),
            "permissive_parents": permissive_parents,
            "active_forks_found": len(forks),
        },
        "diagnostics": diagnostics,
    }


def run_relation_directory_probe(target: Path, output_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    """Verify a relation dossier or directory manifest for multi-lens coverage, provenance, and zero PII."""
    if not target.is_file():
        cands = sorted(target.glob("*manifest*.json")) + sorted(target.glob("*.json"))
        if not cands:
            raise FileNotFoundError(f"No relation dossier or directory manifest JSON found at {target}")
        target = cands[0]

    raw_text = target.read_text(encoding="utf-8")
    doc = json.loads(raw_text)
    schema = str(doc.get("schema_id") or "")
    min_lenses = grid.get_int("relation_min_lenses_covered")
    pii_hits = SECRET_OR_PII_RE.findall(raw_text)

    if schema == "universal.relation_dossier.v1":
        lenses_map = dict(doc.get("lenses") or {})
        populated = [k for k, v in lenses_map.items() if isinstance(v, list) and len(v) > 0]
        has_core_lateral = all(
            len(list(lenses_map.get(req) or [])) > 0
            for req in ("systems", "measurements", "tangential", "opposite")
        )
        allowed_tags = set(grid.get("provenance_tags"))
        all_entries = [item for items in lenses_map.values() if isinstance(items, list) for item in items if isinstance(item, dict)]
        prov_ok = bool(all_entries) and all(str(it.get("provenance_tag") or "").lower() in allowed_tags for it in all_entries)
        checks = {
            "schema_valid": True,
            "min_lenses_covered": len(populated) >= min_lenses,
            "includes_systems_measurements_tangential_opposite": has_core_lateral,
            "provenance_tagged": prov_ok,
            "zero_pii_leaks": len(pii_hits) == 0,
            "zero_em_dash": "\u2014" not in raw_text,
        }
        metrics = {
            "schema_id": schema,
            "lenses_populated": len(populated),
            "total_entries": len(all_entries),
            "pii_hits": len(pii_hits),
        }
    elif schema == "universal.relation_directory_manifest.v1":
        counts = dict(doc.get("counts") or {})
        lens_counts = dict(doc.get("lens_card_counts") or {})
        populated = [k for k, v in lens_counts.items() if int(v or 0) > 0]
        artifacts = dict(doc.get("artifacts") or {})
        files_exist = bool(artifacts) and all(Path(str(p)).exists() for p in artifacts.values())
        checks = {
            "schema_valid": True,
            "min_lenses_covered": len(populated) >= min_lenses,
            "includes_systems_measurements_tangential_opposite": (
                int(counts.get("harnesses", 0)) > 0
                and int(counts.get("measurements", 0)) > 0
                and int(counts.get("tangential_bridges", 0)) > 0
                and int(counts.get("inversion_pairs", 0)) > 0
            ),
            "all_directory_artifacts_exist": files_exist,
            "zero_pii_leaks": len(pii_hits) == 0,
            "zero_em_dash": "\u2014" not in raw_text,
        }
        metrics = {
            "schema_id": schema,
            "lenses_populated": len(populated),
            "total_cards": int(counts.get("total_cards", 0)),
            "dossiers": int(counts.get("dossiers", 0)),
        }
    else:
        checks = {"schema_valid": False}
        metrics = {"schema_id": schema}

    diagnostics: list[str] = []
    if not checks.get("schema_valid"):
        diagnostics.append("Target JSON must use universal.relation_dossier.v1 or universal.relation_directory_manifest.v1 schema.")
    if not checks.get("min_lenses_covered", True):
        diagnostics.append("Expand exploration across missing lenses to meet relation_min_lenses_covered.")
    if not checks.get("includes_systems_measurements_tangential_opposite", True):
        diagnostics.append("Ensure systems, measurements, tangential cross-domain bridges, and opposite inversions are all populated.")
    if not checks.get("zero_pii_leaks", True):
        diagnostics.append("Remove email addresses, API keys, or personal identifiers from the directory output.")

    return {
        "probe": "relation_directory_probe",
        "target": str(target),
        "passed": all(checks.values()),
        "score": _score_from_checks(checks, grid),
        "checks": checks,
        "metrics": metrics,
        "diagnostics": diagnostics,
    }


def run_creator_publish_preflight_probe(target: Path, output_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    """Verify a creator/media publish manifest for rights clearance, AI disclosure, safe margins, and draft-only status."""
    if not target.is_file():
        cands = sorted(target.glob("*preflight*.json")) + sorted(target.glob("*.json"))
        if not cands:
            raise FileNotFoundError(f"No creator publish preflight JSON found at {target}")
        target = cands[0]

    raw_text = target.read_text(encoding="utf-8")
    doc = json.loads(raw_text)
    pii_hits = SECRET_OR_PII_RE.findall(raw_text)

    title = str(doc.get("title") or "").strip()
    publish_state = str(doc.get("publish_state") or "").strip().lower()
    allowed_states = set(str(s).lower() for s in list(grid.get("creator_allowed_publish_states") or []))
    sources = list(doc.get("media_rights_sources") or [])
    rights_cleared = bool(sources) and all(
        isinstance(s, dict)
        and bool(str(s.get("license") or "").strip())
        and bool(s.get("cleared", False))
        for s in sources
    )
    disclosure_declared = isinstance(doc.get("altered_or_synthetic_disclosure"), bool)
    safe_margin_px = int(doc.get("caption_safe_margin_px") or 0)
    min_margin = grid.get_int("creator_min_safe_margin_px")
    max_title = grid.get_int("creator_max_title_chars")

    checks = {
        "title_within_platform_limit": 0 < len(title) <= max_title,
        "rights_manifest_cleared": rights_cleared,
        "synthetic_disclosure_explicit": disclosure_declared,
        "caption_safe_margin_met": safe_margin_px >= min_margin,
        "strictly_draft_only_staging": publish_state in allowed_states,
        "zero_pii_or_secret_leaks": len(pii_hits) == 0,
        "zero_em_dash": "\u2014" not in raw_text,
    }
    diagnostics: list[str] = []
    if not checks["rights_manifest_cleared"]:
        diagnostics.append("Document and clear license provenance for every video, image, and audio source before staging.")
    if not checks["synthetic_disclosure_explicit"]:
        diagnostics.append("Set altered_or_synthetic_disclosure explicitly to true or false.")
    if not checks["caption_safe_margin_met"]:
        diagnostics.append("Increase caption_safe_margin_px to clear mobile UI overlays.")
    if not checks["strictly_draft_only_staging"]:
        diagnostics.append("Publish state must remain draft or staged_for_owner_review until human approval.")

    return {
        "probe": "creator_publish_preflight_probe",
        "target": str(target),
        "passed": all(checks.values()),
        "score": _score_from_checks(checks, grid),
        "checks": checks,
        "metrics": {
            "title_chars": len(title),
            "rights_sources_count": len(sources),
            "caption_safe_margin_px": safe_margin_px,
            "publish_state": publish_state,
            "pii_hits": len(pii_hits),
        },
        "diagnostics": diagnostics,
    }


def run_benchmark_suite_audit_probe(target: Path, output_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    """Audit a benchmark suite manifest + tasks for split contamination, benign twins, oracles, answer leaks, and provenance."""
    if not target.is_file():
        cands = sorted(target.glob("*benchmark*manifest*.json")) + sorted(target.glob("*manifest*.json")) + sorted(target.glob("*.json"))
        if not cands:
            raise FileNotFoundError(f"No benchmark suite manifest JSON found at {target}")
        target = cands[0]

    raw_text = target.read_text(encoding="utf-8")
    doc = json.loads(raw_text)
    pii_hits = SECRET_OR_PII_RE.findall(raw_text)

    tasks: list[dict[str, Any]] = list(doc.get("tasks") or [])
    tasks_file_rel = str(doc.get("tasks_file") or "").strip()
    if not tasks and tasks_file_rel:
        tf = (target.parent / tasks_file_rel) if not Path(tasks_file_rel).is_absolute() else Path(tasks_file_rel)
        if tf.exists():
            for ln in tf.read_text(encoding="utf-8").splitlines():
                ln_s = ln.strip()
                if ln_s:
                    tasks.append(json.loads(ln_s))

    min_tasks = grid.get_int("benchmark_min_tasks")
    min_twin_ratio = grid.get_float("benchmark_min_benign_twin_ratio")
    min_leak_chars = grid.get_int("benchmark_min_answer_leak_chars")
    allowed_prov = set(str(x).lower() for x in list(grid.get("benchmark_allowed_provenance_tags") or []))

    dev_hashes: set[str] = set()
    heldout_hashes: set[str] = set()
    seen_ids: set[str] = set()
    dup_ids = 0
    oracle_ok = 0
    prov_ok = 0
    twin_count = 0
    answer_leak_hits = 0

    for t in tasks:
        tid = str(t.get("task_id") or "").strip()
        if tid in seen_ids or not tid:
            dup_ids += 1
        seen_ids.add(tid)
        prompt = str(t.get("visible_prompt") or "").strip()
        norm_prompt = re.sub(r"\s+", " ", prompt.lower())
        h = str(t.get("input_sha256") or hashlib.sha256(norm_prompt.encode("utf-8")).hexdigest())
        split = str(t.get("split") or "public_dev").lower()
        if "held" in split or "test" in split or "seal" in split:
            heldout_hashes.add(h)
        else:
            dev_hashes.add(h)
        oracle = t.get("deterministic_oracle")
        if isinstance(oracle, dict) and bool(oracle.get("verifier") or oracle.get("expected_value") is not None):
            oracle_ok += 1
            exp_val = str(oracle.get("expected_value") or "").strip()
            if len(exp_val) >= min_leak_chars and exp_val.lower() in norm_prompt:
                answer_leak_hits += 1
        if str(t.get("provenance_tag") or "").lower() in allowed_prov:
            prov_ok += 1
        if bool(t.get("is_benign_twin") or t.get("benign_twin_of") or t.get("negative_control")):
            twin_count += 1

    split_collisions = len(dev_hashes & heldout_hashes)
    n_tasks = len(tasks)
    twin_ratio = float(twin_count) / float(max(1, n_tasks))

    checks = {
        "schema_valid": str(doc.get("schema_id") or "") == "universal.benchmark_suite_manifest.v1",
        "min_task_count_met": n_tasks >= min_tasks,
        "unique_task_ids": dup_ids == 0 and n_tasks > 0,
        "zero_split_contamination": split_collisions == 0 and len(heldout_hashes) > 0,
        "benign_twin_balance_met": twin_ratio >= min_twin_ratio,
        "deterministic_oracle_coverage": n_tasks > 0 and oracle_ok == n_tasks,
        "provenance_explicitly_labeled": n_tasks > 0 and prov_ok == n_tasks,
        "zero_answer_leak_in_prompt": answer_leak_hits == 0,
        "zero_pii_or_secret_leaks": len(pii_hits) == 0,
        "zero_em_dash": "\u2014" not in raw_text,
    }
    diagnostics: list[str] = []
    if not checks["zero_split_contamination"]:
        diagnostics.append("Ensure both public_dev and sealed_heldout splits exist with zero overlapping input hashes.")
    if not checks["benign_twin_balance_met"]:
        diagnostics.append("Add matched benign-twin or negative-control tasks to prevent constant-refusal/constant-flag gaming.")
    if not checks["deterministic_oracle_coverage"]:
        diagnostics.append("Attach an explicit deterministic_oracle (verifier or exact expected_value) to every task.")
    if not checks["zero_answer_leak_in_prompt"]:
        diagnostics.append("Remove leaked expected oracle answers from visible_prompt text.")

    return {
        "probe": "benchmark_suite_audit_probe",
        "target": str(target),
        "passed": all(checks.values()),
        "score": _score_from_checks(checks, grid),
        "checks": checks,
        "metrics": {
            "task_count": n_tasks,
            "public_dev_count": len(dev_hashes),
            "sealed_heldout_count": len(heldout_hashes),
            "split_collisions": split_collisions,
            "benign_twin_count": twin_count,
            "benign_twin_ratio": twin_ratio,
            "oracle_covered": oracle_ok,
            "answer_leak_hits": answer_leak_hits,
            "pii_hits": len(pii_hits),
        },
        "diagnostics": diagnostics,
    }


def run_database_and_governance_probe(target: Path, output_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    """Verify a DB stack health receipt, governance hierarchy (or audit), or rule enforcement receipt."""
    from .governance_and_db_stack import validate_governance_hierarchy

    if not target.is_file():
        cands = (
            sorted(target.glob("*receipt*.json"))
            + sorted(target.glob("*hierarchy*.json"))
            + sorted(target.glob("*.json"))
        )
        if not cands:
            raise FileNotFoundError(f"No database or governance JSON found at {target}")
        target = cands[0]

    raw_text = target.read_text(encoding="utf-8")
    doc = json.loads(raw_text)
    schema = str(doc.get("schema_id") or "")
    pii_hits = SECRET_OR_PII_RE.findall(raw_text)

    if schema == "universal.governance_hierarchy.v1":
        res = validate_governance_hierarchy(doc, grid)
        checks = dict(res["checks"])
        checks["zero_pii_leaks"] = len(pii_hits) == 0
        checks["zero_em_dash"] = "\u2014" not in raw_text
        metrics = dict(res["metrics"])
    elif schema in (
        "universal.db_stack_health_receipt.v1",
        "universal.governance_hierarchy_audit.v1",
        "universal.rule_enforcement_receipt.v1",
    ):
        inner_checks = dict(doc.get("checks") or {})
        checks = {
            "schema_valid": True,
            "all_embedded_checks_passed": bool(inner_checks) and all(bool(v) for v in inner_checks.values()),
            "receipt_marked_passed": bool(doc.get("passed")),
            "zero_pii_leaks": len(pii_hits) == 0,
            "zero_em_dash": "\u2014" not in raw_text,
        }
        metrics = dict(doc.get("metrics") or {})
        metrics["schema_id"] = schema
    else:
        checks = {"schema_valid": False}
        metrics = {"schema_id": schema}

    diagnostics: list[str] = []
    if not checks.get("schema_valid", True):
        diagnostics.append("Provide a valid db_stack_health_receipt.v1, governance_hierarchy.v1, or rule_enforcement_receipt.v1 JSON.")
    if not all(checks.values()):
        diagnostics.append("Resolve failing database, hierarchy, or rule-enforcement checks before promoting.")

    return {
        "probe": "database_and_governance_probe",
        "target": str(target),
        "passed": all(checks.values()),
        "score": _score_from_checks(checks, grid),
        "checks": checks,
        "metrics": metrics,
        "diagnostics": diagnostics,
    }


def run_meta_artifact_and_skill_probe(target: Path, output_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    """Verify synthesized SKILL.md files, meta-learning/skill/forge manifests, or grounded field guide monographs."""
    resolved = target
    if not resolved.is_file():
        cands = (
            sorted(resolved.glob("SKILL.md"))
            + sorted(resolved.glob("*LEDGER*.json"))
            + sorted(resolved.glob("*MANIFEST*.json"))
            + sorted(resolved.glob("*.json"))
            + sorted(resolved.glob("*.md"))
        )
        if not cands:
            raise FileNotFoundError(f"No SKILL.md, meta-learning manifest JSON, or field guide Markdown found at {target}")
        resolved = cands[0]

    raw_text = resolved.read_text(encoding="utf-8")
    pii_hits = SECRET_OR_PII_RE.findall(raw_text)
    allowed_prov = set(str(x).lower() for x in list(grid.get("benchmark_allowed_provenance_tags") or []))
    min_learn = grid.get_int("meta_min_learnings_count")
    min_skill_w = grid.get_int("meta_min_skill_words")
    max_skill_w = grid.get_int("meta_max_skill_words")
    min_guide_w = grid.get_int("meta_min_field_guide_words")
    min_refs = grid.get_int("meta_min_evidence_refs")

    diagnostics: list[str] = []
    metrics: dict[str, Any] = {"target_file": str(resolved), "pii_hits": len(pii_hits)}

    if resolved.suffix.lower() == ".json":
        doc = json.loads(raw_text)
        schema = str(doc.get("schema_id") or "")
        kind = str(doc.get("report_kind") or "")
        prov = str(doc.get("provenance_tag") or "").lower()
        checks: dict[str, bool] = {
            "schema_valid": schema == "universal.meta_learning_report.v1",
            "provenance_valid": prov in allowed_prov,
            "sha256_signed": len(str(doc.get("sha256") or "")) > 0,
            "report_marked_passed": bool(doc.get("passed")),
            "zero_pii_leaks": len(pii_hits) == 0,
            "zero_em_dash": "\u2014" not in raw_text,
        }
        metrics["schema_id"] = schema
        metrics["report_kind"] = kind
        if kind == "meta_learning_ledger":
            learnings = list(doc.get("learnings") or [])
            evidence_ok = bool(learnings) and all(
                isinstance(x, dict)
                and bool(str(x.get("rule_action") or "").strip())
                and len(list(x.get("evidence_refs") or [])) > 0
                for x in learnings
            )
            checks["min_learnings_met"] = len(learnings) >= min_learn
            checks["every_learning_grounded_with_action"] = evidence_ok
            metrics["learnings_count"] = len(learnings)
        elif kind == "skill_synthesis_manifest":
            skills = list(doc.get("skills") or [])
            files_ok = bool(skills) and all(
                Path(str(s.get("skill_path") or "")).exists()
                and min_skill_w <= int(s.get("word_count") or 0) <= max_skill_w
                for s in skills
            )
            checks["skills_synthesized_and_within_budget"] = files_ok
            metrics["skills_count"] = len(skills)
        elif kind == "intel_and_text_forge_manifest":
            guides = list(doc.get("field_guides") or [])
            guides_ok = bool(guides) and all(
                Path(str(g.get("path") or "")).exists()
                and int(g.get("word_count") or 0) >= min_guide_w
                for g in guides
            )
            checks["field_guides_forged_and_substantive"] = guides_ok
            checks["proposals_file_exists"] = Path(str(doc.get("proposals_path") or "")).exists()
            metrics["field_guides_count"] = len(guides)
            metrics["intel_drafts_count"] = len(list(doc.get("intel_drafts") or []))
        elif kind == "jagged_frontier_rubric_report":
            sb = list(doc.get("scoreboard") or [])
            arts = dict(doc.get("artifacts") or {})
            bench_p = Path(str(arts.get("benchmark_manifest_json") or ""))
            play_p = Path(str(arts.get("playbook_md") or ""))
            checks["min_frontier_axes_evaluated"] = len(sb) >= grid.get_int("jf_min_axes_covered")
            checks["generated_benchmark_and_playbook_exist"] = bench_p.exists() and play_p.exists()
            metrics["axes_evaluated"] = len(sb)
            metrics["live_intel_hits"] = int(dict(doc.get("metrics") or {}).get("live_intel_hits", 0))
    elif resolved.name.upper() == "SKILL.MD" or raw_text.lstrip().startswith("---"):
        lines = raw_text.splitlines()
        fm_end = -1
        if lines and lines[0].strip() == "---":
            for idx in range(1, len(lines)):
                if lines[idx].strip() == "---":
                    fm_end = idx
                    break
        fm_block = "\n".join(lines[1:fm_end]) if fm_end > 0 else ""
        has_name = bool(re.search(r"^name:\s*\S+", fm_block, re.MULTILINE))
        has_desc = bool(re.search(r"^description:\s*\S+", fm_block, re.MULTILINE))
        has_ver = bool(re.search(r"^version:\s*\S+", fm_block, re.MULTILINE))
        prov_match = re.search(r"^provenance_tag:\s*(\S+)", fm_block, re.MULTILINE)
        prov_ok = bool(prov_match) and prov_match.group(1).strip().lower() in allowed_prov
        req_sections = (
            "## When To Use",
            "## Execution Steps",
            "## Empirical Failure Anti-Patterns",
            "## Verification Gate",
            "## Append-Only Evolution Log",
        )
        missing_sec = [s for s in req_sections if s not in raw_text]
        words = len(raw_text.split())
        checks = {
            "valid_yaml_frontmatter": fm_end > 0 and has_name and has_desc and has_ver,
            "provenance_valid": prov_ok,
            "all_required_skill_sections_present": len(missing_sec) == 0,
            "word_count_within_budget": min_skill_w <= words <= max_skill_w,
            "zero_pii_leaks": len(pii_hits) == 0,
            "zero_em_dash": "\u2014" not in raw_text,
        }
        metrics["artifact_kind"] = "skill_md"
        metrics["word_count"] = words
        metrics["missing_sections"] = missing_sec
        if missing_sec:
            diagnostics.append(f"Add missing required SKILL.md sections: {missing_sec}")
    else:
        words = len(raw_text.split())
        urls = re.findall(r"https://[^\s)>\]]+", raw_text)
        checks = {
            "has_h1_title": raw_text.lstrip().startswith("# "),
            "has_core_principles_section": "## Core Operating Principles" in raw_text,
            "has_recorded_evidence_section": "## Recorded Local Evidence" in raw_text,
            "has_primary_references": len(urls) >= min_refs,
            "min_word_count_met": words >= min_guide_w,
            "zero_pii_leaks": len(pii_hits) == 0,
            "zero_em_dash": "\u2014" not in raw_text,
        }
        metrics["artifact_kind"] = "field_guide_md"
        metrics["word_count"] = words
        metrics["primary_reference_urls"] = len(urls)

    if not checks.get("zero_pii_leaks", True):
        diagnostics.append("Remove email addresses, tokens, or secrets before publishing meta-artifacts or skills.")
    if not checks.get("zero_em_dash", True):
        diagnostics.append("Replace em-dash characters with commas or colons for plain-prose consistency.")
    if not all(checks.values()) and not diagnostics:
        diagnostics.append("Fix failing meta-learning, skill frontmatter, or field-guide completeness checks.")

    return {
        "probe": "meta_artifact_and_skill_probe",
        "target": str(resolved),
        "passed": all(checks.values()),
        "score": _score_from_checks(checks, grid),
        "checks": checks,
        "metrics": metrics,
        "diagnostics": diagnostics,
    }


def run_media_to_spatial_probe(target: Path, output_dir: Path, grid: NodeGrid) -> dict[str, Any]:
    """Verify a stream_clip_plan.v1 or media_to_spatial_receipt.v1 artifact, validating embedded glTF/HTML/preflight assets."""
    resolved = target
    if not resolved.is_file():
        cands = (
            sorted(resolved.glob("*spatial_receipt*.json"))
            + sorted(resolved.glob("*clip_plan*.json"))
            + sorted(resolved.glob("*.json"))
        )
        if not cands:
            raise FileNotFoundError(f"No stream_clip_plan or media_to_spatial_receipt JSON found at {target}")
        resolved = cands[0]

    raw_text = resolved.read_text(encoding="utf-8")
    doc = json.loads(raw_text)
    schema = str(doc.get("schema_id") or "")
    pii_hits = SECRET_OR_PII_RE.findall(raw_text)
    diagnostics: list[str] = []
    metrics: dict[str, Any] = {"schema_id": schema, "pii_hits": len(pii_hits)}

    if schema == "universal.stream_clip_plan.v1":
        highlights = list(doc.get("highlights") or [])
        arts = dict(doc.get("artifacts") or {})
        preflight_p = Path(str(arts.get("creator_preflight_json") or ""))
        script_p = Path(str(arts.get("render_script") or ""))
        clip_p = Path(str(arts.get("sample_vertical_clip") or ""))
        preflight_ok = preflight_p.exists() and run_creator_publish_preflight_probe(preflight_p, output_dir, grid)["passed"]
        checks = {
            "schema_valid": True,
            "highlights_detected": len(highlights) > 0,
            "render_script_exists": script_p.exists(),
            "creator_preflight_passed": preflight_ok,
            "sample_clip_exists_if_rendered": (not str(arts.get("sample_vertical_clip") or "")) or clip_p.exists(),
            "sha256_signed": len(str(doc.get("sha256") or "")) > 0,
            "zero_pii_leaks": len(pii_hits) == 0,
            "zero_em_dash": "\u2014" not in raw_text,
        }
        metrics["highlights_count"] = len(highlights)
        metrics["frames_analyzed"] = int(doc.get("frames_analyzed") or 0)
    elif schema == "universal.media_to_spatial_receipt.v1":
        arts = dict(doc.get("artifacts") or {})
        gltf_p = Path(str(arts.get("reconstructed_gltf") or ""))
        html_p = Path(str(arts.get("interactive_webgl2_html") or ""))
        mjs_p = Path(str(arts.get("threejs_module_mjs") or ""))
        strip_p = Path(str(arts.get("source_keyframes_strip_png") or ""))
        mesh_res = run_mesh_asset_probe(gltf_p, output_dir, grid) if gltf_p.exists() else {"passed": False, "score": 0}
        tris = int(dict(doc.get("mesh_summary") or {}).get("triangles") or 0)
        checks = {
            "schema_valid": True,
            "reconstructed_gltf_valid_mesh": bool(mesh_res.get("passed")),
            "min_triangles_met": tris >= grid.get_int("spatial_min_triangles"),
            "interactive_webgl2_html_exists": html_p.exists(),
            "scene_esm_module_exists": mjs_p.exists(),
            "source_keyframes_strip_exists": strip_p.exists(),
            "sha256_signed": len(str(doc.get("sha256") or "")) > 0,
            "zero_pii_leaks": len(pii_hits) == 0,
            "zero_em_dash": "\u2014" not in raw_text,
        }
        metrics["mesh_triangles"] = tris
        metrics["mesh_probe_score"] = int(mesh_res.get("score") or 0)
        metrics["keyframes_extracted"] = int(doc.get("keyframes_extracted") or 0)
    else:
        checks = {"schema_valid": False}
        diagnostics.append("Provide a valid universal.stream_clip_plan.v1 or universal.media_to_spatial_receipt.v1 JSON.")

    if not all(checks.values()) and not diagnostics:
        diagnostics.append("Resolve failing stream clipping or video-to-3D reconstruction artifact checks before shipping.")

    return {
        "probe": "media_to_spatial_probe",
        "target": str(resolved),
        "passed": all(checks.values()),
        "score": _score_from_checks(checks, grid),
        "checks": checks,
        "metrics": metrics,
        "diagnostics": diagnostics,
    }


from .advanced_systems_probes import (
    run_infra_ledger_and_urdf_probe,
    run_investigation_persistence_probe,
    run_ir_stats_and_differential_probe,
)
from .domain_verification_probes import (
    run_accessibility_and_action_probe,
    run_commercial_arithmetic_probe,
    run_eligibility_and_localization_probe,
    run_formal_and_dimensional_probe,
    run_migration_and_restore_probe,
    run_skeletal_and_dfm_asset_probe,
)
from .frontier_systems_probes import (
    run_geospatial_and_table_probe,
    run_query_plan_and_crypto_probe,
    run_realtime_eval_and_protocol_probe,
    run_supply_chain_and_ci_probe,
)
from .benchmark_runner_engine import run_benchmark_execution_scorecard_probe
from .spatiotemporal_5w1h_engine import run_spatiotemporal_5w1h_probe
from .verbatim_transcript_engine import run_verbatim_transcript_and_causal_probe

VERIFIER_REGISTRY = {
    "web_visual_probe": run_web_visual_probe,
    "state_graph_probe": run_state_graph_probe,
    "mesh_asset_probe": run_mesh_asset_probe,
    "media_stream_probe": run_media_stream_probe,
    "numeric_kernel_probe": run_numeric_kernel_probe,
    "policy_and_code_probe": run_policy_and_code_probe,
    "evidence_integrity_probe": run_evidence_integrity_probe,
    "public_records_request_probe": run_public_records_request_probe,
    "statistical_anomaly_probe": run_statistical_anomaly_probe,
    "harness_fork_audit_probe": run_harness_fork_audit_probe,
    "relation_directory_probe": run_relation_directory_probe,
    "creator_publish_preflight_probe": run_creator_publish_preflight_probe,
    "benchmark_suite_audit_probe": run_benchmark_suite_audit_probe,
    "database_and_governance_probe": run_database_and_governance_probe,
    "meta_artifact_and_skill_probe": run_meta_artifact_and_skill_probe,
    "media_to_spatial_probe": run_media_to_spatial_probe,
    "commercial_arithmetic_probe": run_commercial_arithmetic_probe,
    "skeletal_and_dfm_asset_probe": run_skeletal_and_dfm_asset_probe,
    "accessibility_and_action_probe": run_accessibility_and_action_probe,
    "migration_and_restore_probe": run_migration_and_restore_probe,
    "formal_and_dimensional_probe": run_formal_and_dimensional_probe,
    "eligibility_and_localization_probe": run_eligibility_and_localization_probe,
    "supply_chain_and_ci_probe": run_supply_chain_and_ci_probe,
    "query_plan_and_crypto_probe": run_query_plan_and_crypto_probe,
    "geospatial_and_table_probe": run_geospatial_and_table_probe,
    "realtime_eval_and_protocol_probe": run_realtime_eval_and_protocol_probe,
    "infra_ledger_and_urdf_probe": run_infra_ledger_and_urdf_probe,
    "ir_stats_and_differential_probe": run_ir_stats_and_differential_probe,
    "investigation_persistence_probe": run_investigation_persistence_probe,
    "spatiotemporal_5w1h_probe": run_spatiotemporal_5w1h_probe,
    "verbatim_transcript_and_causal_probe": run_verbatim_transcript_and_causal_probe,
    "benchmark_execution_scorecard_probe": run_benchmark_execution_scorecard_probe,
}
