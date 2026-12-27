# OpenVaultAtlas Harness | Go 1.23+ (Concurrent Spiders, CLI, Static Services) | Plain Operator (SMB Friendly) | Audit, Hardening and Refactor Pack

- **Profile:** `profile_vault_atlas` (`open-vault`)
- **Language Runtime:** `go` (`Go 1.23+ (Concurrent Spiders, CLI, Static Services)`)
- **Style Direction:** `plain_operator` (`Plain Operator (SMB Friendly)`)
- **Prompt Pack Mode:** `audit_and_hardening` (`Audit, Hardening and Refactor Pack`)
- **Objective:** Hunt hardcoded literals, PII/secret leaks, visual/audio defects, numerical drift, broken links, and unverified claims, fixing all defects with proof receipts.
- **Intel Preflight Endpoint:** `https://intel.teleionlabs.com/mcp` and `https://intel.teleionlabs.com/items.json`

## 1. Visual and Structural Style Direction
Short plain sentences, large readable type, zero jargon, zero em dashes, immediate actionable numbers and one clear next step.

## 2. Preflight Queries (Run Before Generating Code)
- `SQLite FTS5 indexing`
- `Cloudflare R2 storage pricing`
- `Python hashlib sha256 verification`
- `open data archival storage`
- `OpenVaultAtlas Harness Go`
- `OpenVaultAtlas Harness concurrency`
- `OpenVaultAtlas Harness CLI`
- `OpenVaultAtlas Harness HTTP`
- `OpenVaultAtlas Harness SQLite`

## 3. Language Build and Test Commands
- Build: `go build ./...`
- Test: `go test -race ./...`

## 4. Mandatory Rules and Idioms
- Never delete source files without triple verification (MD5/SHA-256, remote size parity, and active-writer check).
- Firewall private PII strictly to local pointers (lives: private) and never upload sensitive raw bytes to public surfaces.
- Keep every chunk size, retry curve, and disk-headroom ceiling in a declarative vault_grid.json.
- Use context.Context timeouts, per-host rate limiters, and race-tested concurrency (`go test -race`).
- Load every retry, concurrency, and timeout setting from a declarative JSON grid.

## 5. Automated Headless Verification Gates
- `policy_and_code_probe`
- `numeric_kernel_probe`
