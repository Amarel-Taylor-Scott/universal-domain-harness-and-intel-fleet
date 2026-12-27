---
name: open-api-endpoint-scout
description: Discovers, audits, and catalogs REST/GraphQL/WebSocket endpoints across APIs.guru OpenAPI specs, RapidAPI hubs, Public-APIs, gaming/media/AI/cloud APIs, recording exact auth schemes, free-tier quotas, per-unit pricing, and live schema verification.
---

# OpenAPIEndpointScout Harness (`open-api-endpoint-scout`)

Discovers, audits, and catalogs REST/GraphQL/WebSocket endpoints across APIs.guru OpenAPI specs, RapidAPI hubs, Public-APIs, gaming/media/AI/cloud APIs, recording exact auth schemes, free-tier quotas, per-unit pricing, and live schema verification.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-api-endpoint-scout --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`evidence_integrity_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-api-endpoint-scout --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Verify every endpoint URL, HTTP status, OpenAPI version, auth scheme, and free-tier/pricing unit directly from primary provider documentation or live spec endpoints.
- Never leak API keys, bearer tokens, or private RapidAPI secrets into catalogs or public Intel submissions.
