---
name: open-verbatim-transcript-auditor
description: Parses verbatim courtroom, congressional, and regulatory hearing transcripts into SHA-256 content-addressed line ranges, automatically surfacing prior inconsistent statements and cross-exhibit impeachments.
---

# OpenVerbatimTranscriptAuditor Speaker-Turn Lineage & Cross-Examination Impeachment Harness (`open-verbatim-transcript-auditor`)

Parses verbatim courtroom, congressional, and regulatory hearing transcripts into SHA-256 content-addressed line ranges, automatically surfacing prior inconsistent statements and cross-exhibit impeachments.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-verbatim-transcript-auditor --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`verbatim_transcript_and_causal_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-verbatim-transcript-auditor --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Cite exact exhibit_id, line_start, line_end, speaker, and turn_sha256 for every extracted assertion.
- Declare every detected prior_inconsistent_statement or cross_exhibit_impeachment conflict explicitly.
