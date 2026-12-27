---
name: open-kubernetes-iac-guard
description: Infrastructure-as-code and cluster security harness (Kubernetes, OpenTofu, Helm, Docker) mechanically rejecting privileged containers, missing runAsNonRoot/readOnlyRootFilesystem flags, missing CPU/memory limits, :latest tags, and 0.0.0.0/0 admin ports.
---

# OpenKubernetesIaCGuard Container, Cluster & Cloud Policy Hardening Harness (`open-kubernetes-iac-guard`)

Infrastructure-as-code and cluster security harness (Kubernetes, OpenTofu, Helm, Docker) mechanically rejecting privileged containers, missing runAsNonRoot/readOnlyRootFilesystem flags, missing CPU/memory limits, :latest tags, and 0.0.0.0/0 admin ports.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-kubernetes-iac-guard --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`infra_ledger_and_urdf_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-kubernetes-iac-guard --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Enforce runAsNonRoot: true, readOnlyRootFilesystem: true, explicit CPU/memory limits, and pinned image tags on every workload.
- Fail closed on privileged containers or public 0.0.0.0/0 exposure of SSH or database ports.
