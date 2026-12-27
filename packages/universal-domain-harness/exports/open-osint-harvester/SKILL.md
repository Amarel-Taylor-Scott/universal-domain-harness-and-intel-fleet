---
name: open-osint-harvester
description: Compliant, transparent multi-engine OSINT research and scraping harness combining 133 public search engines, /llms.txt, sitemap.xml, JSON-LD, and local hybrid RAG+graph indexing.
---

# OpenOSINTHarvester Harness (`open-osint-harvester`)

Compliant, transparent multi-engine OSINT research and scraping harness combining 133 public search engines, /llms.txt, sitemap.xml, JSON-LD, and local hybrid RAG+graph indexing.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-osint-harvester --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`evidence_integrity_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-osint-harvester --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Use transparent User-Agent, obey robots.txt, pace per host, and never attempt CAPTCHA, WAF, or login-wall bypasses.
- Triangulate public claims across at least two independent primary origins and index entities into the local Hybrid RAG + Graph store.
- Never scrape or publish private personal profiles, emails, phone numbers, or social-group posts.
