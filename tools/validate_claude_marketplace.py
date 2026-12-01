#!/usr/bin/env python3
"""Validate the HSO Claude Code marketplace and its skills-only plugin package."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME_PATTERN = re.compile(r"^[a-z][a-z0-9-]*$")
VERSION_PATTERN = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?$")
FRONTMATTER_PATTERN = re.compile(r"\A---\n(?P<meta>.*?)\n---\n(?P<body>.*)\Z", re.DOTALL)


def read_json(path: Path) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"{path.relative_to(ROOT)}: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{path.relative_to(ROOT)}: expected a JSON object")
    return value


def required_text(value: dict, key: str, label: str) -> str:
    item = value.get(key)
    if not isinstance(item, str) or not item.strip():
        raise ValueError(f"{label}: missing non-empty {key}")
    return item.strip()


def validate() -> int:
    marketplace_path = ROOT / ".claude-plugin" / "marketplace.json"
    marketplace = read_json(marketplace_path)

    marketplace_name = required_text(marketplace, "name", "marketplace")
    if not NAME_PATTERN.fullmatch(marketplace_name):
        raise ValueError("marketplace.name must be a lowercase hyphenated identifier")

    owner = marketplace.get("owner")
    if not isinstance(owner, dict):
        raise ValueError("marketplace.owner must be an object")
    required_text(owner, "name", "marketplace.owner")

    entries = marketplace.get("plugins")
    if not isinstance(entries, list) or not entries:
        raise ValueError("marketplace.plugins must be a non-empty array")

    seen_names: set[str] = set()
    total_skills = 0
    for index, entry in enumerate(entries):
        label = f"marketplace.plugins[{index}]"
        if not isinstance(entry, dict):
            raise ValueError(f"{label} must be an object")

        name = required_text(entry, "name", label)
        if not NAME_PATTERN.fullmatch(name):
            raise ValueError(f"{label}.name must be a lowercase hyphenated identifier")
        if name in seen_names:
            raise ValueError(f"duplicate marketplace plugin name: {name}")
        seen_names.add(name)

        source = required_text(entry, "source", label)
        if not source.startswith("./") or source.startswith("/") or "\\" in source:
            raise ValueError(f"{label}.source must be a safe relative path beginning with ./")
        relative = Path(source[2:])
        if any(part in {"", ".", ".."} for part in relative.parts):
            raise ValueError(f"{label}.source contains an invalid path segment")
        plugin_root = (ROOT / relative).resolve()
        if not plugin_root.is_relative_to(ROOT.resolve()):
            raise ValueError(f"{label}.source escapes the repository root")
        if not plugin_root.is_dir():
            raise ValueError(f"{label}.source directory does not exist: {source}")

        manifest = read_json(plugin_root / ".claude-plugin" / "plugin.json")
        manifest_name = required_text(manifest, "name", f"{source}/.claude-plugin/plugin.json")
        if name != manifest_name:
            raise ValueError(f"{label}.name must match plugin.json name ({manifest_name})")
        if not NAME_PATTERN.fullmatch(manifest_name):
            raise ValueError(f"{source}: invalid plugin manifest name")
        version = required_text(manifest, "version", f"{source}/plugin.json")
        if not VERSION_PATTERN.fullmatch(version):
            raise ValueError(f"{source}: plugin version must be semantic X.Y.Z")
        required_text(manifest, "description", f"{source}/plugin.json")
        if not isinstance(manifest.get("author"), dict) or not str(manifest["author"].get("name", "")).strip():
            raise ValueError(f"{source}: plugin manifest requires author.name")

        # This first HSO adapter is intentionally skills-only. Adding executable
        # or network-facing components requires a separate security review.
        for forbidden in ("hooks", "mcpServers", "lspServers"):
            if forbidden in manifest:
                raise ValueError(f"{source}: {forbidden} requires a separate adapter security review")

        skills_root = plugin_root / "skills"
        if not skills_root.is_dir():
            raise ValueError(f"{source}: missing skills/ directory")
        skill_dirs = sorted(path for path in skills_root.iterdir() if path.is_dir())
        if not skill_dirs:
            raise ValueError(f"{source}: no skill directories found")

        skill_names: set[str] = set()
        for skill_dir in skill_dirs:
            skill_file = skill_dir / "SKILL.md"
            if not skill_file.is_file():
                raise ValueError(f"{skill_dir.relative_to(ROOT)}: missing SKILL.md")
            content = skill_file.read_text(encoding="utf-8")
            match = FRONTMATTER_PATTERN.match(content)
            if not match:
                raise ValueError(f"{skill_file.relative_to(ROOT)}: invalid YAML frontmatter block")
            metadata = match.group("meta")
            name_match = re.search(r"^name:\s*([a-z][a-z0-9-]*)\s*$", metadata, re.MULTILINE)
            description_match = re.search(r"^description:\s*(\S.*)$", metadata, re.MULTILINE)
            if not name_match or not description_match:
                raise ValueError(f"{skill_file.relative_to(ROOT)}: name and description frontmatter are required")
            skill_name = name_match.group(1)
            if skill_name != skill_dir.name:
                raise ValueError(f"{skill_file.relative_to(ROOT)}: frontmatter name must match its directory")
            if skill_name in skill_names:
                raise ValueError(f"{source}: duplicate skill name {skill_name}")
            skill_names.add(skill_name)
            if not match.group("body").strip():
                raise ValueError(f"{skill_file.relative_to(ROOT)}: skill body is empty")
            total_skills += 1

    print(f"PASS: {marketplace_path.relative_to(ROOT)} is valid JSON with {len(entries)} plugin entry")
    print(f"PASS: {len(seen_names)} marketplace entries resolve to matching plugin manifests")
    print(f"PASS: {total_skills} skills have valid frontmatter and non-empty bodies")
    print("PASS: plugin components remain inside the marketplace repository; no path traversal")
    print("PASS: skills-only adapter has no hooks or MCP/LSP server declarations")
    print("NOTE: this is repository structural validation, not Claude Code host activation or runtime proof")
    return total_skills


if __name__ == "__main__":
    try:
        validate()
    except (ValueError, OSError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
