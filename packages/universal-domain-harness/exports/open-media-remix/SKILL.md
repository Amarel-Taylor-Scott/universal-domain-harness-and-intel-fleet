---
name: open-media-remix
description: Rights-gated, deterministic local FFmpeg media remix harness covering beat syncing, reframing, cutaway splicing, caption safe-zones, and loudness QC.
---

# OpenMediaRemix Harness (`open-media-remix`)

Rights-gated, deterministic local FFmpeg media remix harness covering beat syncing, reframing, cutaway splicing, caption safe-zones, and loudness QC.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-media-remix --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`media_stream_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-media-remix --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Fail closed on missing rights metadata; only remix cleared or CC0/owned media atoms.
- Always place atrim before aresample in FFmpeg filtergraphs and escape filter paths cleanly.
- Verify caption readability, zero frozen segments, and clip-safe audio peak before output.
