"""Generates ready-to-use CLI launchers, MCP configs, and coding-agent drop-in kits for all profiles."""
from __future__ import annotations

import json
import os
import stat
from pathlib import Path
from typing import Any

from .grid_kernel import NodeGrid, ProfileRegistry


def emit_profile_dropins(
    pkg_root: Path,
    kernel_grid: NodeGrid,
    registry: ProfileRegistry,
    exports_root: Path,
) -> dict[str, Any]:
    """Write AGENTS.md, CLAUDE.md, cursor_rule.mdc, SKILL.md, mcp_config.json, and run_harness.sh per profile."""
    exports_root.mkdir(parents=True, exist_ok=True)
    cli_path = pkg_root / "src" / "harness_cli.py"
    mcp_path = pkg_root / "src" / "mcp_server.py"
    intel_mcp_url = f"{str(kernel_grid.get('intel_base_url')).rstrip('/')}/mcp"
    generated: dict[str, str] = {}

    for pid, cfg in registry.profiles.items():
        alias = str(cfg.get("alias") or pid)
        display = str(cfg.get("display_name") or pid)
        summary = str(cfg.get("summary") or "")
        rules = list(cfg.get("synthesis_rules") or [])
        verifiers = list(cfg.get("verifiers") or [])
        out_dir = exports_root / alias
        out_dir.mkdir(parents=True, exist_ok=True)

        rules_md = "\n".join(f"- {r}" for r in rules)
        verifiers_md = ", ".join(f"`{v}`" for v in verifiers)
        agent_instructions = (
            f"# {display} (`{alias}`)\n\n"
            f"{summary}\n\n"
            f"## Required Workflow\n\n"
            f"1. **Preflight first:** Run `harness_preflight` (or `python3 {cli_path} preflight --profile {alias} --task \"...\"`) "
            f"before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.\n"
            f"2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.\n"
            f"3. **Headless verification gate ({verifiers_md}):** Run `harness_verify` (or `python3 {cli_path} verify --profile {alias} --target <path>`) "
            f"and fix every reported diagnostic before finishing.\n"
            f"4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.\n\n"
            f"## Domain Rules\n\n"
            f"{rules_md}\n"
        )

        (out_dir / "AGENTS.md").write_text(agent_instructions, encoding="utf-8")
        (out_dir / "CLAUDE.md").write_text(agent_instructions, encoding="utf-8")
        cursor_mdc = (
            "---\n"
            f"description: {display} retrieval-first and headless-verified workflow\n"
            "alwaysApply: true\n"
            "---\n\n"
            + agent_instructions
        )
        (out_dir / "cursor_rule.mdc").write_text(cursor_mdc, encoding="utf-8")
        skill_md = (
            "---\n"
            f"name: {alias}\n"
            f"description: {summary}\n"
            "---\n\n"
            + agent_instructions
        )
        (out_dir / "SKILL.md").write_text(skill_md, encoding="utf-8")

        mcp_cfg = {
            "mcpServers": {
                "teleion-intel": {
                    "type": "http",
                    "url": intel_mcp_url,
                },
                f"{alias}-verifier": {
                    "command": "python3",
                    "args": [str(mcp_path)],
                    "env": {"UNIVERSAL_HARNESS_DEFAULT_PROFILE": alias},
                },
            }
        }
        (out_dir / "mcp_config.json").write_text(json.dumps(mcp_cfg, indent=1) + "\n", encoding="utf-8")

        launcher = (
            "#!/usr/bin/env bash\n"
            "set -euo pipefail\n"
            f"exec python3 \"{cli_path}\" \"$@\" --profile \"{alias}\"\n"
        )
        launcher_path = out_dir / "run_harness.sh"
        launcher_path.write_text(launcher, encoding="utf-8")
        os.chmod(
            launcher_path,
            stat.S_IRUSR | stat.S_IWUSR | stat.S_IXUSR | stat.S_IRGRP | stat.S_IXGRP | stat.S_IROTH | stat.S_IXOTH,
        )
        generated[alias] = str(out_dir)

    return {"exports_root": str(exports_root), "profiles": generated}
