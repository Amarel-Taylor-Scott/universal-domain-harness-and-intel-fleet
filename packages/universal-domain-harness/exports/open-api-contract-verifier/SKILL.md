---
name: open-api-contract-verifier
description: Deterministic REST, GraphQL, and MCP tool-schema contract harness diffing baseline vs candidate endpoints to catch removed routes, dropped response fields, and unversioned new required request parameters before release.
---

# OpenAPIContractVerifier Schema Diff & Backward-Compatibility Harness (`open-api-contract-verifier`)

Deterministic REST, GraphQL, and MCP tool-schema contract harness diffing baseline vs candidate endpoints to catch removed routes, dropped response fields, and unversioned new required request parameters before release.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-api-contract-verifier --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`formal_and_dimensional_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-api-contract-verifier --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Fail closed on any removed endpoint, dropped response field, or newly required request parameter unless major_version_bumped is explicitly true.
- Verify zero PII or live tokens inside example request/response fixtures.
