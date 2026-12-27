---
name: open-multi-agent-protocol-auditor
description: Multi-agent protocol and orchestration harness (MCP, Agent2Agent A2A) verifying delegation graph cycle bounds, max hop/turn ceilings, dollar budget caps, retry idempotency keys, and untrusted-input sanitization.
---

# OpenMultiAgentProtocolAuditor MCP/A2A Handoff, Loop-Guard & Budget Harness (`open-multi-agent-protocol-auditor`)

Multi-agent protocol and orchestration harness (MCP, Agent2Agent A2A) verifying delegation graph cycle bounds, max hop/turn ceilings, dollar budget caps, retry idempotency keys, and untrusted-input sanitization.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-multi-agent-protocol-auditor --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`realtime_eval_and_protocol_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-multi-agent-protocol-auditor --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Guard every cyclic agent handoff graph with strict max_handoff_hops and dollar budget caps.
- Require idempotency keys on side-effecting retries and sanitize untrusted external strings before tool dispatch.
