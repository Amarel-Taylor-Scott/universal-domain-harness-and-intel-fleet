---
name: open-payment-ledger-reconciler
description: Double-entry accounting and payment-webhook reconciliation harness (TigerBeetle, Beancount) mechanically verifying sum(debits) == sum(credits) on every journal posting, unique idempotency keys, and exact Assets == Liabilities + Equity balance sheets.
---

# OpenPaymentLedgerReconciler Double-Entry Balance & Idempotency Harness (`open-payment-ledger-reconciler`)

Double-entry accounting and payment-webhook reconciliation harness (TigerBeetle, Beancount) mechanically verifying sum(debits) == sum(credits) on every journal posting, unique idempotency keys, and exact Assets == Liabilities + Equity balance sheets.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-payment-ledger-reconciler --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`infra_ledger_and_urdf_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-payment-ledger-reconciler --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Enforce exact debit == credit balance on every multi-posting journal entry and unique idempotency keys against webhook retries.
- Verify Assets == Liabilities + Equity within cent tolerance and keep private account numbers strictly local.
