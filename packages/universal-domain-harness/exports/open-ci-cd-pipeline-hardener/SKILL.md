---
name: open-ci-cd-pipeline-hardener
description: CI/CD workflow hardening harness auditing GitHub Actions YAML for explicit least-privilege permissions, 40-char commit-SHA action pinning, bounded job timeouts, and zero pull_request_target script-injection traps.
---

# OpenCICDPipelineHardener Workflow SHA-Pinning, Least-Privilege & Timeout Harness (`open-ci-cd-pipeline-hardener`)

CI/CD workflow hardening harness auditing GitHub Actions YAML for explicit least-privilege permissions, 40-char commit-SHA action pinning, bounded job timeouts, and zero pull_request_target script-injection traps.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-ci-cd-pipeline-hardener --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`supply_chain_and_ci_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-ci-cd-pipeline-hardener --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Pin every third-party action to a full 40-character commit SHA and declare minimal permissions explicitly.
- Set bounded timeout-minutes on every job and forbid untrusted pull_request_target interpolation.
