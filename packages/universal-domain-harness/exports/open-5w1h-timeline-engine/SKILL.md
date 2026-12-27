---
name: open-5w1h-timeline-engine
description: Spatiotemporal world-state investigator modeling Who, What, Where (with WGS84 coords), When, Why (recorded vs inferred_lead), and How at every moment in time, automatically flagging overlapping bilocation and Haversine impossible-travel alibi conflicts and generating 6-axis Question Lattices.
---

# Open5W1HTimelineEngine Moment-in-Time Who/What/Where/When/Why/How Reconstructor (`open-5w1h-timeline-engine`)

Spatiotemporal world-state investigator modeling Who, What, Where (with WGS84 coords), When, Why (recorded vs inferred_lead), and How at every moment in time, automatically flagging overlapping bilocation and Haversine impossible-travel alibi conflicts and generating 6-axis Question Lattices.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-5w1h-timeline-engine --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`spatiotemporal_5w1h_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-5w1h-timeline-engine --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Populate Who, What, Where, When, Why (tagged recorded, inferred_lead, or unknown), and How on every timestamped moment with SHA-256 exhibit linkage.
- Flag every overlapping bilocation or physically impossible Haversine travel-speed transition explicitly in detected_conflicts.
