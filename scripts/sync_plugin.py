"""Validate and install persuasion-growth-forge plugin into ~/.gemini/config/plugins/."""

from __future__ import annotations

import json
import os
import re
import shutil
from pathlib import Path


ALLOWED_PLUGIN_FIELDS = {
    "$schema", "name", "displayName", "version", "description", "disabled",
    "logo", "suggestedPrompts", "skills", "author", "homepage",
    "repository", "license", "keywords", "extensions",
}


def validate_plugin_dir(src_dir: Path) -> dict[str, object]:
    manifest_path = src_dir / "plugin.json"
    if not manifest_path.exists():
        raise FileNotFoundError(f"Missing plugin.json in {src_dir}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    unknown = set(manifest.keys()) - ALLOWED_PLUGIN_FIELDS
    if unknown:
        raise ValueError(f"Unknown top-level fields in plugin.json: {sorted(unknown)}")
    name = manifest.get("name", "")
    if not re.fullmatch(r"[a-z0-9-]+", name):
        raise ValueError(f"Invalid plugin name (must be lowercase kebab-case): {name!r}")

    logo = manifest.get("logo")
    if logo and not (src_dir / logo).exists():
        raise FileNotFoundError(f"Missing logo asset: {src_dir / logo}")

    prompts = manifest.get("suggestedPrompts", [])
    if len(prompts) > 3:
        raise ValueError(f"suggestedPrompts has {len(prompts)} entries (max 3 recommended)")

    skills = []
    for skill_md in sorted((src_dir / "skills").glob("*/SKILL.md")):
        txt = skill_md.read_text(encoding="utf-8")
        if not txt.startswith("---"):
            raise ValueError(f"Missing YAML frontmatter in {skill_md}")
        if "name:" not in txt[:500] or "description:" not in txt[:600]:
            raise ValueError(f"Missing name/description frontmatter in {skill_md}")
        for link in re.findall(r"\]\((\./[^)#]+)\)", txt):
            target = (skill_md.parent / link).resolve()
            if not target.exists():
                raise FileNotFoundError(f"Broken relative link {link} in {skill_md}")
        skills.append(skill_md.parent.name)

    agents = []
    if (src_dir / "agents").exists():
        for agent_md in sorted((src_dir / "agents").glob("*.md")):
            atxt = agent_md.read_text(encoding="utf-8")
            if not atxt.startswith("---") or "subagent: true" not in atxt[:600]:
                raise ValueError(f"Invalid subagent frontmatter in {agent_md}")
            agents.append(agent_md.stem)
    rules = (src_dir / "rules" / "AGENTS.md").exists()

    return {
        "name": name,
        "skills": skills,
        "agents": agents,
        "has_rules": rules,
        "prompts_count": len(prompts),
    }


def install_plugin(src_dir: Path, target_root: Path) -> dict[str, object]:
    summary = validate_plugin_dir(src_dir)
    dest = target_root / str(summary["name"])
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(src_dir, dest)
    return {**summary, "installed_to": str(dest)}


if __name__ == "__main__":
    root = Path(os.environ.get("BOOK_FORGE_ROOT", Path(__file__).resolve().parents[1]))
    src = root / "plugin_src"
    dest_root = Path.home() / ".gemini" / "config" / "plugins"
    print(json.dumps(install_plugin(src, dest_root), indent=2))
