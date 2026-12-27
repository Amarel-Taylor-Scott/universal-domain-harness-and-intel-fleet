---
name: open-web-perf-a11y
description: Web accessibility and performance engineering harness auditing exact WCAG 2.2 luminance contrast (>= 4.5:1), semantic landmarks, image alt coverage, responsive viewport configuration, payload budgets, and headless browser vitals.
---

# OpenWebPerfA11y WCAG 2.2 Contrast, Landmarks & Core Web Vitals Harness (`open-web-perf-a11y`)

Web accessibility and performance engineering harness auditing exact WCAG 2.2 luminance contrast (>= 4.5:1), semantic landmarks, image alt coverage, responsive viewport configuration, payload budgets, and headless browser vitals.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-web-perf-a11y --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`accessibility_and_action_probe`, `web_visual_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-web-perf-a11y --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Verify WCAG 2.2 text-to-background luminance contrast >= 4.5:1 mathematically rather than guessing visually.
- Require lang attribute, responsive viewport meta, main/h1 landmarks, complete img alt text, and tight payload budgets.
