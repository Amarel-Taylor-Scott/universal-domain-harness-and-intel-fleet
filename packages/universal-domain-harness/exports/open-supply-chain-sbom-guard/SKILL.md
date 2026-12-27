---
name: open-supply-chain-sbom-guard
description: Software supply-chain security harness auditing CycloneDX/SPDX SBOM manifests for exact version pinning (zero latest/caret drift), permissive SPDX license hygiene, SHA-256 checksums, and zero critical CVEs.
---

# OpenSupplyChainSBOMGuard Exact Dependency Pin, SPDX & CVE Harness (`open-supply-chain-sbom-guard`)

Software supply-chain security harness auditing CycloneDX/SPDX SBOM manifests for exact version pinning (zero latest/caret drift), permissive SPDX license hygiene, SHA-256 checksums, and zero critical CVEs.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-supply-chain-sbom-guard --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`supply_chain_and_ci_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-supply-chain-sbom-guard --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Reject floating latest/caret/wildcard dependency versions and require SHA-256 hashes on every component.
- Fail closed on any critical CVE or non-permissive license leak into MIT packages.
