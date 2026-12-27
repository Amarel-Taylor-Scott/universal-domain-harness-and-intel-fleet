---
name: open-hierarchy-orchestrator
description: Models, verifies, and enforces multi-tier agent and organizational hierarchies (Constitution -> Executive Coordinator -> Independent Reviewers & DB Architects -> Builders & Spiders -> Sandboxed Leaf Probes), guaranteeing acyclic DAG authority, permission ceilings, escalation paths, and Maker != Checker separation.
---

# OpenHierarchyOrchestrator Multi-Tier Governance Harness (`open-hierarchy-orchestrator`)

Models, verifies, and enforces multi-tier agent and organizational hierarchies (Constitution -> Executive Coordinator -> Independent Reviewers & DB Architects -> Builders & Spiders -> Sandboxed Leaf Probes), guaranteeing acyclic DAG authority, permission ceilings, escalation paths, and Maker != Checker separation.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-hierarchy-orchestrator --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`database_and_governance_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-hierarchy-orchestrator --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Reject any hierarchy with authority cycles, orphan parent roles, privilege escalation above constitutional ceilings, or builders holding self-approval powers.
- Every non-root role must declare an explicit escalation target and minimum 0-100 confidence floor.
