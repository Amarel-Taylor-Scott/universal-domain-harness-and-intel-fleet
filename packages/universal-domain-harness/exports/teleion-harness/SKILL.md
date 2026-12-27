---
name: teleion-harness
description: Retrieval-first business and engineering harness backed by public Intel and private Org Brains with zero-hardcoded AST, privacy, and plain-word verification.
---

# TeleionLabs Harness (`teleion-harness`)

Retrieval-first business and engineering harness backed by public Intel and private Org Brains with zero-hardcoded AST, privacy, and plain-word verification.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile teleion-harness --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile teleion-harness --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Query intel.teleionlabs.com and any authorized private Org Brain before writing code or quoting numbers.
- Put every tunable threshold, timeout, and limit inside a declarative *_grid.json file.
- Never leak personal emails, phone numbers, API keys, or private customer data into public outputs.
- Use plain words, avoid em dashes, label every number as recorded, benchmark, or modeled, and report a 0 to 100 analog confidence score.
