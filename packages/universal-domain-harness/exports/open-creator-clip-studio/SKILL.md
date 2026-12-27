---
name: open-creator-clip-studio
description: Rights-gated faceless YouTube, automated video clipping, and multi-platform social staging harness enforcing explicit media licensing, synthetic/altered content disclosure, caption safe-zones, EBU R128 loudness, and strictly draft-only human-approval staging.
---

# OpenCreatorClipStudio Harness (`open-creator-clip-studio`)

Rights-gated faceless YouTube, automated video clipping, and multi-platform social staging harness enforcing explicit media licensing, synthetic/altered content disclosure, caption safe-zones, EBU R128 loudness, and strictly draft-only human-approval staging.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-creator-clip-studio --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`creator_publish_preflight_probe`, `media_stream_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-creator-clip-studio --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Enforce fail-closed rights clearance for every source clip, music track, and voiceover; never re-upload copyrighted content without documented license or permission.
- Require explicit synthetic/altered-media disclosure metadata, verified 9:16 or 16:9 caption safe margins, and clip-safe EBU R128 audio.
- Keep all external channel publishing strictly draft-only (staged_for_owner_review) and never automate deceptive account farms or anti-bot evasion.
