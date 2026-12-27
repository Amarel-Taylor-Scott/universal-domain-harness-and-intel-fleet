# Open3DDesign Harness | Python 3.12+ (Stdlib / Data / Automation) | Blueprint and CAD Schematic | Audit, Hardening and Refactor Pack

- **Profile:** `profile_spatial_assets` (`open-3ddesign`)
- **Language Runtime:** `python` (`Python 3.12+ (Stdlib / Data / Automation)`)
- **Style Direction:** `blueprint_cad` (`Blueprint and CAD Schematic`)
- **Prompt Pack Mode:** `audit_and_hardening` (`Audit, Hardening and Refactor Pack`)
- **Objective:** Hunt hardcoded literals, PII/secret leaks, visual/audio defects, numerical drift, broken links, and unverified claims, fixing all defects with proof receipts.
- **Intel Preflight Endpoint:** `https://intel.teleionlabs.com/mcp` and `https://intel.teleionlabs.com/items.json`

## 1. Visual and Structural Style Direction
Orthographic or calibrated perspective framing, real-world metric dimensions, clear structural callouts, grid lines, and engineering tolerances.

## 2. Preflight Queries (Run Before Generating Code)
- `Poly Haven CC0 3D models`
- `CC0 PBR textures`
- `Blender GLB export PBR`
- `LOD collision proxy`
- `Open3DDesign Harness PyPI`
- `Open3DDesign Harness Python`
- `Open3DDesign Harness Polars`
- `Open3DDesign Harness DuckDB`
- `Open3DDesign Harness stdlib`

## 3. Language Build and Test Commands
- Build: `python3 -m py_compile src/*.py`
- Test: `python3 -m unittest discover -s tests -v`

## 4. Mandatory Rules and Idioms
- Model at real-world metric scale with clean object pivots and applied transforms.
- Verify manifold topology, normals, UVs, PBR material bindings, and triangle budgets before export.
- Separate visual hero meshes from simplified collision proxies and LOD tiers.
- Store material roughness, IOR, scale, and LOD targets in a declarative asset_grid.json.
- Prefer Python stdlib first; keep all thresholds and budgets in a declarative *_grid.json.
- Enforce zero hardcoded numeric literals via AST tests and type annotations.

## 5. Automated Headless Verification Gates
- `mesh_asset_probe`
