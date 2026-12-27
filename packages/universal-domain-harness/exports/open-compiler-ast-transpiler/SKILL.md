---
name: open-compiler-ast-transpiler
description: Polyglot transpiler, AST rewrite, and parser-engineering harness (Tree-sitter, Ruff, LLVM) verifying 100% differential input/output equivalence across paired reference and translated test vectors.
---

# OpenCompilerASTTranspiler Differential Equivalence & Parser Harness (`open-compiler-ast-transpiler`)

Polyglot transpiler, AST rewrite, and parser-engineering harness (Tree-sitter, Ruff, LLVM) verifying 100% differential input/output equivalence across paired reference and translated test vectors.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-compiler-ast-transpiler --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`ir_stats_and_differential_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-compiler-ast-transpiler --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Prove exact output equivalence across representative and edge-case test vectors against the reference implementation.
- Never skip failing edge vectors or alter reference oracle outputs to force a match.
