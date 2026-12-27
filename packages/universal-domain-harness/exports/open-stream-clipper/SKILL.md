---
name: open-stream-clipper
description: Full livestream and long-form video clipping harness combining FFmpeg frame sampling, motion/edge/contrast highlight window detection, Whisper/VAD transcript timing, 9:16 vertical crop + loudness normalization, caption safe-margin auditing, and strictly draft-only publish preflight.
---

# OpenStreamClipper Highlight Detection, Vertical Reframing & Rights-Gated Clipping Harness (`open-stream-clipper`)

Full livestream and long-form video clipping harness combining FFmpeg frame sampling, motion/edge/contrast highlight window detection, Whisper/VAD transcript timing, 9:16 vertical crop + loudness normalization, caption safe-margin auditing, and strictly draft-only publish preflight.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-stream-clipper --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`media_to_spatial_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-stream-clipper --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Score candidate highlight windows quantitatively from frame motion deltas, structural edge complexity, and audio/contrast peaks rather than fixed timestamps.
- Keep every output strictly draft_only / staged_for_owner_review with explicit media rights provenance and caption safe margins.
