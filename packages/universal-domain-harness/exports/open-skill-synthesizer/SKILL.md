---
name: open-skill-synthesizer
description: Synthesizes and incrementally evolves lint-verified, executable SKILL.md packages with YAML frontmatter, grounded empirical failure anti-patterns, runnable verification commands, and append-only evolution logs (ACE / Voyager pattern).
---

# OpenSkillSynthesizer Executable SKILL.md Creation & Evolution Harness (`open-skill-synthesizer`)

Synthesizes and incrementally evolves lint-verified, executable SKILL.md packages with YAML frontmatter, grounded empirical failure anti-patterns, runnable verification commands, and append-only evolution logs (ACE / Voyager pattern).

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-skill-synthesizer --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`meta_artifact_and_skill_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-skill-synthesizer --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Preserve prior entries in the Append-Only Evolution Log on every update so concrete edge-case knowledge is never overwritten by brevity bias.
- Validate every generated SKILL.md with meta_artifact_and_skill_probe for frontmatter, required sections, word budgets, zero PII, and zero em dashes.
