---
name: open-audio-code-synth
description: Synthesizes original copyright-free procedural music, sound effects, and adaptive Foley cues from code (NumPy PCM, Web Audio API, Tone.js, Strudel, SuperCollider, Faust) with soft-limiter peak safety (< -0.3 dBFS), FFmpeg spectrogram/waveform packaging, and media_stream_probe verification.
---

# OpenAudioCodeSynth Procedural Music, Foley & Clip-Safe PCM Synthesis Harness (`open-audio-code-synth`)

Synthesizes original copyright-free procedural music, sound effects, and adaptive Foley cues from code (NumPy PCM, Web Audio API, Tone.js, Strudel, SuperCollider, Faust) with soft-limiter peak safety (< -0.3 dBFS), FFmpeg spectrogram/waveform packaging, and media_stream_probe verification.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-audio-code-synth --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`media_stream_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-audio-code-synth --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Apply deterministic soft-limiting and peak calibration so audio peaks never exceed max_audio_peak_dbfs (-0.3 dBFS).
- Synthesize 100% original procedural waveforms from code so media rights provenance is cleanly Original-Owned.
