---
name: open-voice-rtc-telephony-ops
description: Real-time voice agent and WebRTC telephony harness (LiveKit, Pipecat, Whisper.cpp, Kokoro) auditing exact end-to-end turn latency (VAD + STT + LLM TTFT + TTS TTFB + transport <= 800 ms), barge-in interruption, recording consent disclosure, and clip-safe audio.
---

# OpenVoiceRTCTelephonyOps Real-Time Turn-Latency, Barge-In & Consent Harness (`open-voice-rtc-telephony-ops`)

Real-time voice agent and WebRTC telephony harness (LiveKit, Pipecat, Whisper.cpp, Kokoro) auditing exact end-to-end turn latency (VAD + STT + LLM TTFT + TTS TTFB + transport <= 800 ms), barge-in interruption, recording consent disclosure, and clip-safe audio.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-voice-rtc-telephony-ops --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`realtime_eval_and_protocol_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-voice-rtc-telephony-ops --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Budget every turn stage (VAD, STT, LLM TTFT, TTS TTFB, network transport) and verify total latency <= 800 ms.
- Require explicit barge-in interruption handling, call-recording consent disclosure, and peak audio <= -0.3 dBFS.
