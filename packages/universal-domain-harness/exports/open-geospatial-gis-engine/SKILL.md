---
name: open-geospatial-gis-engine
description: Geospatial, service-territory, and route-planning harness mechanically verifying WGS84 [lon, lat] bounds (catching swapped coordinates), closed polygon rings, exact great-circle Haversine route distances, and travel-speed feasibility.
---

# OpenGeospatialGISEngine GeoJSON, WGS84 Bounds & Haversine Route Harness (`open-geospatial-gis-engine`)

Geospatial, service-territory, and route-planning harness mechanically verifying WGS84 [lon, lat] bounds (catching swapped coordinates), closed polygon rings, exact great-circle Haversine route distances, and travel-speed feasibility.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-geospatial-gis-engine --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`geospatial_and_table_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-geospatial-gis-engine --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Enforce GeoJSON RFC 7946 [longitude, latitude] ordering inside [-180, 180] x [-90, 90] and closed polygon rings.
- Cross-check declared route distances and drive hours mathematically via great-circle Haversine bounds.
