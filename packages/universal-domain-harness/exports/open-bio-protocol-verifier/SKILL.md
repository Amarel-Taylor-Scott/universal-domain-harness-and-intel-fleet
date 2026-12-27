---
name: open-bio-protocol-verifier
description: Lawful educational and research protocol verification harness checking SI/molar dilution conservation (C1*V1 == C2*V2), temperature and pH physical safety ranges, and primary DOI/PubMed/ClinicalTrials.gov citations.
---

# OpenBioProtocolVerifier SI Dimensional, Dilution & Citation Audit Harness (`open-bio-protocol-verifier`)

Lawful educational and research protocol verification harness checking SI/molar dilution conservation (C1*V1 == C2*V2), temperature and pH physical safety ranges, and primary DOI/PubMed/ClinicalTrials.gov citations.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-bio-protocol-verifier --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`formal_and_dimensional_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-bio-protocol-verifier --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Verify exact molar/volumetric conservation (C1*V1 == C2*V2) and physical temperature/pH bounds deterministically.
- Attach primary DOI or official registry citations to every empirical parameter.
