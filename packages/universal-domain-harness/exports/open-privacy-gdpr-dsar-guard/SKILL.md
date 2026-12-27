---
name: open-privacy-gdpr-dsar-guard
description: Privacy engineering harness auditing dataset inventories to enforce declared lawful basis, finite retention TTLs, encryption at rest, DSAR deletion support, and zero raw PII fields in public logs.
---

# OpenPrivacyGDPRDSARGuard Data-Map, Retention TTL & Zero-PII Log Harness (`open-privacy-gdpr-dsar-guard`)

Privacy engineering harness auditing dataset inventories to enforce declared lawful basis, finite retention TTLs, encryption at rest, DSAR deletion support, and zero raw PII fields in public logs.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-privacy-gdpr-dsar-guard --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`infra_ledger_and_urdf_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-privacy-gdpr-dsar-guard --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Require explicit lawful basis, finite retention_days, encryption at rest, and DSAR deletion support on every dataset.
- Fail closed if raw PII field names (email, phone, ssn, password, credit_card) appear in public logs.
