"""Declarative multi-language, multi-style, and multi-prompt-pack variation compiler.

Combines any specialized harness profile with any declared language runtime, aesthetic
style, and prompt pack mode into ready-to-run prompt packs, starter code, and manifests.
Zero hardcoded magic numbers and strictly domain-agnostic symbol names.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .grid_kernel import NodeGrid, ProfileRegistry


class VariationAxisRegistry:
    """Loads language, style, and prompt-pack variation axes from variation_axes_grid.json."""

    def __init__(self, raw: dict[str, Any]) -> None:
        self.schema_id = str(raw.get("schema_id", ""))
        self.languages: dict[str, dict[str, Any]] = dict(raw.get("languages") or {})
        self.styles: dict[str, dict[str, Any]] = dict(raw.get("styles") or {})
        self.prompt_packs: dict[str, dict[str, Any]] = dict(raw.get("prompt_packs") or {})
        self.curated_matrix: list[dict[str, str]] = list(raw.get("curated_showcase_matrix") or [])

    @classmethod
    def from_file(cls, path: Path) -> "VariationAxisRegistry":
        return cls(json.loads(path.read_text(encoding="utf-8")))

    def combination_count(self, profile_count: int) -> int:
        return int(profile_count) * len(self.languages) * len(self.styles) * len(self.prompt_packs)

    def list_axes(self) -> dict[str, Any]:
        return {
            "languages": list(self.languages.keys()),
            "styles": list(self.styles.keys()),
            "prompt_packs": list(self.prompt_packs.keys()),
            "curated_showcase_count": len(self.curated_matrix),
        }


def compile_variation(
    profile_name: str,
    language_id: str,
    style_id: str,
    prompt_pack_id: str,
    registry: ProfileRegistry,
    axes: VariationAxisRegistry,
    kernel_grid: NodeGrid,
    out_dir: Path | None = None,
) -> dict[str, Any]:
    """Compile one (profile, language, style, prompt_pack) variation into markdown, starter code, and JSON."""
    pid, pcfg = registry.resolve(profile_name)
    if language_id not in axes.languages:
        raise KeyError(f"Unknown language variation: {language_id}")
    if style_id not in axes.styles:
        raise KeyError(f"Unknown style variation: {style_id}")
    if prompt_pack_id not in axes.prompt_packs:
        raise KeyError(f"Unknown prompt_pack variation: {prompt_pack_id}")

    lang = axes.languages[language_id]
    style = axes.styles[style_id]
    pack = axes.prompt_packs[prompt_pack_id]
    alias = str(pcfg.get("alias") or pid)
    display = str(pcfg.get("display_name") or pid)
    intel_base = str(kernel_grid.get("intel_base_url")).rstrip("/")

    combined_queries = list(pcfg.get("preflight_queries") or []) + [
        f"{display} {kw}" for kw in list(lang.get("intel_keywords") or [])[: kernel_grid.get_int("max_preflight_queries_per_run")]
    ]
    verifiers = list(pcfg.get("verifiers") or [])
    rules = list(pcfg.get("synthesis_rules") or []) + list(lang.get("idiom_rules") or [])

    lines = [
        f"# {display} | {lang['display_name']} | {style['display_name']} | {pack['display_name']}",
        "",
        f"- **Profile:** `{pid}` (`{alias}`)",
        f"- **Language Runtime:** `{language_id}` (`{lang['display_name']}`)",
        f"- **Style Direction:** `{style_id}` (`{style['display_name']}`)",
        f"- **Prompt Pack Mode:** `{prompt_pack_id}` (`{pack['display_name']}`)",
        f"- **Objective:** {pack['objective']}",
        f"- **Intel Preflight Endpoint:** `{intel_base}/mcp` and `{intel_base}/items.json`",
        "",
        "## 1. Visual and Structural Style Direction",
        style["direction"],
        "",
        "## 2. Preflight Queries (Run Before Generating Code)",
    ]
    for q in combined_queries:
        lines.append(f"- `{q}`")
    lines.extend([
        "",
        "## 3. Language Build and Test Commands",
        f"- Build: `{lang['build_command']}`",
        f"- Test: `{lang['test_command']}`",
        "",
        "## 4. Mandatory Rules and Idioms",
    ])
    for rule in rules:
        lines.append(f"- {rule}")
    lines.extend([
        "",
        "## 5. Automated Headless Verification Gates",
    ])
    for vname in verifiers:
        lines.append(f"- `{vname}`")
    lines.append("")

    prompt_md = "\n".join(lines).replace(" \u2014 ", ", ").replace("\u2014", ", ")
    starter_code = str(lang.get("starter_template") or "").format(
        display_name=display,
        alias=alias,
        style_id=style_id,
        style_name=style["display_name"],
    )
    ext = str(lang.get("file_extension") or "txt")
    variation_slug = f"{alias}__{language_id}__{style_id}__{prompt_pack_id}"

    manifest = {
        "schema_id": "universal.domain_harness_variation_bundle.v1",
        "variation_slug": variation_slug,
        "profile_id": pid,
        "alias": alias,
        "language": language_id,
        "style": style_id,
        "prompt_pack": prompt_pack_id,
        "build_command": lang["build_command"],
        "test_command": lang["test_command"],
        "verifiers": verifiers,
        "starter_file": f"starter.{ext}",
    }

    written_files: dict[str, str] = {}
    if out_dir is not None:
        target_dir = out_dir / variation_slug
        target_dir.mkdir(parents=True, exist_ok=True)
        p_md = target_dir / "PROMPT_PACK.md"
        p_st = target_dir / f"starter.{ext}"
        p_mf = target_dir / "variation_manifest.json"
        p_md.write_text(prompt_md, encoding="utf-8")
        p_st.write_text(starter_code, encoding="utf-8")
        p_mf.write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
        written_files = {"prompt_pack_md": str(p_md), "starter_code": str(p_st), "manifest_json": str(p_mf)}

    return {
        "manifest": manifest,
        "prompt_markdown": prompt_md,
        "starter_code": starter_code,
        "written_files": written_files,
    }


def export_curated_variations(
    registry: ProfileRegistry,
    axes: VariationAxisRegistry,
    kernel_grid: NodeGrid,
    out_root: Path,
) -> dict[str, Any]:
    """Export the curated showcase matrix of multi-language/style/prompt-pack bundles."""
    out_root.mkdir(parents=True, exist_ok=True)
    exported: list[dict[str, Any]] = []
    for spec in axes.curated_matrix:
        res = compile_variation(
            spec["profile"],
            spec["language"],
            spec["style"],
            spec["prompt_pack"],
            registry,
            axes,
            kernel_grid,
            out_dir=out_root,
        )
        exported.append(res["manifest"])
    return {
        "total_possible_combinations": axes.combination_count(len(registry.profiles)),
        "exported_curated_count": len(exported),
        "out_root": str(out_root),
        "bundles": exported,
    }
