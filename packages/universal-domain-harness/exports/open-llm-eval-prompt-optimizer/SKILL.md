---
name: open-llm-eval-prompt-optimizer
description: DSPy/TextGrad-aligned prompt and agent optimizer enforcing minimum sample denominators, strict non-regression vs baseline accuracy, bounded cost multipliers, and >= 95% structured JSON validity.
---

# OpenLLMEvalPromptOptimizer Non-Regression, Cost & JSON Fidelity Harness (`open-llm-eval-prompt-optimizer`)

DSPy/TextGrad-aligned prompt and agent optimizer enforcing minimum sample denominators, strict non-regression vs baseline accuracy, bounded cost multipliers, and >= 95% structured JSON validity.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-llm-eval-prompt-optimizer --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`realtime_eval_and_protocol_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-llm-eval-prompt-optimizer --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Report raw passed/total denominators rather than cherry-picked examples; block promotion on any accuracy regression.
- Measure token/dollar cost alongside accuracy so improvements never hide runaway spend.
