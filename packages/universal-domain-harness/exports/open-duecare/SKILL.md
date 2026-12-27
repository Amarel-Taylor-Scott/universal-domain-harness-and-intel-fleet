---
name: open-duecare
description: DueCare adapter, evidence-review, and harm-flag audit harness compatible with duecare-eval-public (jev-typed, chat-messages, jsonl-batch).
---

# OpenDueCare Harness (`open-duecare`)

DueCare adapter, evidence-review, and harm-flag audit harness compatible with duecare-eval-public (jev-typed, chat-messages, jsonl-batch).

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-duecare --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`evidence_integrity_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-duecare --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Preserve exact executed input bytes and hashes; keep hidden references strictly outside model payloads.
- Keep raw choices, extracted values, and policy guards separate; report requested, attempted, usable, and assessed denominators.
- Distinguish proposed tool actions from executed tool calls and observed postconditions; never present a fixture as measured benchmark performance.
