---
name: open-formal-verifier
description: Formal verification harness covering Lean 4, Verus, Kani, TLA+, and Z3/SMT-LIB specifications, mechanically rejecting proof cheats (sorry, admit, assume_unchecked), counting verified proof obligations, and checking solver satisfaction.
---

# OpenFormalVerifier Proof Obligations, SMT & Spec-Driven Verification Harness (`open-formal-verifier`)

Formal verification harness covering Lean 4, Verus, Kani, TLA+, and Z3/SMT-LIB specifications, mechanically rejecting proof cheats (sorry, admit, assume_unchecked), counting verified proof obligations, and checking solver satisfaction.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-formal-verifier --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`formal_and_dimensional_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-formal-verifier --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Fail closed on any sorry, admit, assume_unchecked, or vacuous axiom shortcut.
- Encode concrete safety invariants and verify zero counterexamples via Z3, Lean, Verus, Kani, or TLA+.
