#!/usr/bin/env python3
"""Validate the HSO Vetta marketplace source and skills-only package."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / ".vetta" / "marketplace.source.json"
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+(?:[-+][A-Za-z0-9.-]+)?$")


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"{path.relative_to(ROOT)}: {exc}") from exc


def parse_frontmatter(text: str) -> dict[str, str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("SKILL.md must begin with YAML frontmatter")
    try:
        end = lines.index("---", 1)
    except ValueError as exc:
        raise ValueError("SKILL.md frontmatter is not closed") from exc
    result: dict[str, str] = {}
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            raise ValueError(f"Unsupported frontmatter line: {line!r}")
        key, value = line.split(":", 1)
        result[key.strip()] = value.strip().strip('"').strip("'")
    return result


def validate() -> list[str]:
    errors: list[str] = []
    manifest = load_json(MANIFEST)
    if manifest.get("schemaVersion") != 3:
        errors.append("marketplace source must use schemaVersion 3")
    if manifest.get("name") != "hso-governed-engineering-skills":
        errors.append("unexpected marketplace name")
    if manifest.get("repository") != "https://github.com/hsaidno-cpu/Hypersystem-Orchestrator":
        errors.append("repository identity mismatch")
    if manifest.get("minAppVersion") != "0.6.42":
        errors.append("minimum Vetta version must match assessed host baseline 0.6.42")

    abilities = manifest.get("abilities")
    if not isinstance(abilities, list) or not abilities:
        return errors + ["marketplace must contain at least one ability"]

    expected_slugs = {
        "hso-ecosystem-audit",
        "hso-bounded-engineering",
        "hso-evidence-assurance",
    }
    seen: set[str] = set()
    found: set[str] = set()

    for ability in abilities:
        slug = ability.get("slug", "")
        found.add(slug)
        if ability.get("type") != "skill":
            errors.append(f"{slug}: only skill entries are allowed")
        if not SLUG_RE.fullmatch(slug):
            errors.append(f"{slug!r}: invalid slug")
        if slug in seen:
            errors.append(f"{slug}: duplicate slug")
        seen.add(slug)
        if not VERSION_RE.fullmatch(ability.get("version", "")):
            errors.append(f"{slug}: invalid version")
        if ability.get("license") != "Apache-2.0":
            errors.append(f"{slug}: expected HSO Apache-2.0 license declaration")

        source_path = ability.get("source", {}).get("path", "")
        rel_path = Path(source_path)
        if rel_path.is_absolute() or ".." in rel_path.parts or not source_path.startswith("abilities/skills/"):
            errors.append(f"{slug}: unsafe or non-skill source.path {source_path!r}")
            continue
        package_dir = ROOT / rel_path
        if not package_dir.is_dir():
            errors.append(f"{slug}: source package directory is missing")
            continue
        if any(path.is_symlink() for path in package_dir.rglob("*")):
            errors.append(f"{slug}: symlinks are prohibited in skill packages")

        skill_file = package_dir / "SKILL.md"
        metadata_file = package_dir / "ability.json"
        if not skill_file.is_file() or not metadata_file.is_file():
            errors.append(f"{slug}: SKILL.md and ability.json are required")
            continue
        frontmatter = parse_frontmatter(skill_file.read_text(encoding="utf-8"))
        metadata = load_json(metadata_file)
        expected_frontmatter = {
            "name": slug,
            "description": ability.get("description"),
            "version": ability.get("version"),
        }
        for field, expected in expected_frontmatter.items():
            if frontmatter.get(field) != expected:
                errors.append(f"{slug}: SKILL.md frontmatter {field} differs from marketplace source")
        for field in ("type", "slug", "name", "description", "version", "configVersion", "license"):
            if metadata.get(field) != ability.get(field):
                errors.append(f"{slug}: ability.json {field} differs from marketplace source")
        if metadata.get("schemaVersion") != 1:
            errors.append(f"{slug}: ability.json schemaVersion must be 1")

        allowed_files = {"SKILL.md", "ability.json"}
        actual_files = {path.name for path in package_dir.iterdir() if path.is_file()}
        if actual_files != allowed_files:
            errors.append(f"{slug}: unexpected package files {sorted(actual_files - allowed_files)}")

    if found != expected_slugs:
        errors.append(f"expected exactly {sorted(expected_slugs)}, found {sorted(found)}")

    return errors


def main() -> int:
    errors = validate()
    print(json.dumps({
        "marketplace": "hso-governed-engineering-skills",
        "ability_count": 3,
        "skill_slugs": [
            "hso-ecosystem-audit",
            "hso-bounded-engineering",
            "hso-evidence-assurance",
        ],
        "adapter_status": "STATIC_VALIDATION_PASS" if not errors else "STATIC_VALIDATION_FAIL",
        "host_activation": "NOT_RUN",
        "errors": errors,
    }, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
