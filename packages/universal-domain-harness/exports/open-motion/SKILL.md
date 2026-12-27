---
name: open-motion
description: Motion graphics, programmatic video, and animation harness (Remotion, FFmpeg, GSAP, Canvas2D, procedural shaders) verifying frame-0 hook, active motion delta, audio headroom, and stream integrity.
---

# OpenMotionAnimation Harness (`open-motion`)

Motion graphics, programmatic video, and animation harness (Remotion, FFmpeg, GSAP, Canvas2D, procedural shaders) verifying frame-0 hook, active motion delta, audio headroom, and stream integrity.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-motion --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`media_stream_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-motion --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Design an immediate frame-0 visual hook (never open on empty black frames).
- Eliminate frozen spans by keeping continuous intentional camera, typographic, or shader motion across beats.
- Guarantee WCAG-readable contrast for overlays and captions inside title-safe zones.
- Verify audio streams are clip-safe (peak <= -0.3 dBFS) and output a multi-frame filmstrip contact sheet alongside QC metrics.
