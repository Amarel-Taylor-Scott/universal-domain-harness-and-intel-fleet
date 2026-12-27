---
name: open-root-cause-debugger
description: Systematic multi-hop debugging harness refusing symptom patches until a minimal reproduction exists, competing root-cause hypotheses and H_null are tested against live traces, and regression tests verify the true root cause.
---

# OpenRootCauseDebugger Multi-Hop Software Defect & Falsification Harness (`open-root-cause-debugger`)

Systematic multi-hop debugging harness refusing symptom patches until a minimal reproduction exists, competing root-cause hypotheses and H_null are tested against live traces, and regression tests verify the true root cause.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-root-cause-debugger --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`investigation_persistence_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-root-cause-debugger --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Test at least two competing root-cause explanations plus an environmental/input null hypothesis before declaring root cause.
- Record ruled-out paths in dead_end_registry and verify every fix with an automated failing-first test.
