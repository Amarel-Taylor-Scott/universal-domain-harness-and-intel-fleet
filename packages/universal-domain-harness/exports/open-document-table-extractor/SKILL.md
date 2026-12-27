---
name: open-document-table-extractor
description: Document OCR and table extraction harness (Docling, Marker, PyMuPDF) mechanically reconciling every extracted line item (qty * unit_price == line_total), subtotal sums, and grand totals (subtotal + tax - discount) to catch decimal and OCR slips.
---

# OpenDocumentTableExtractor Receipt, Invoice & Ledger Reconciliation Harness (`open-document-table-extractor`)

Document OCR and table extraction harness (Docling, Marker, PyMuPDF) mechanically reconciling every extracted line item (qty * unit_price == line_total), subtotal sums, and grand totals (subtotal + tax - discount) to catch decimal and OCR slips.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-document-table-extractor --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`geospatial_and_table_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-document-table-extractor --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Never trust raw OCR output without verifying qty * unit_price == line_total and subtotal + tax - discount == grand_total within cent tolerance.
- Keep private customer invoices strictly local and zero-PII in public logs.
