#!/usr/bin/env python3
"""Validate the source-referenced HSO Agent Registry projection."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

try:
    from tools.build_hso_agent_registry import (
        OUTPUT, ROOT, RUNTIME_CAPABILITIES, PLUGIN_CATALOG, build_registry
    )
except ImportError:
    from build_hso_agent_registry import (
        OUTPUT, ROOT, RUNTIME_CAPABILITIES, PLUGIN_CATALOG, build_registry
    )

SCHEMA_PATH = ROOT / "contracts" / "hso-agent-registry.schema.json"


def _load(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot read {path}: {exc}") from exc


def validate_registry_data(registry: dict[str, Any], *, root: Path = ROOT, compare_sources: bool = True):
    schema = _load(SCHEMA_PATH)
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    errors = sorted(
        validator.iter_errors(registry),
        key=lambda item: (list(item.absolute_path), item.message),
    )
    if errors:
        detail = "; ".join(
            f"{'/'.join(map(str, error.absolute_path)) or '<root>'}: {error.message}"
            for error in errors[:12]
        )
        raise ValueError(f"Registry JSON Schema validation failed: {detail}")

    subject_ids = [subject["subject_id"] for subject in registry["subjects"]]
    if len(subject_ids) != len(set(subject_ids)):
        raise ValueError("Duplicate subject_id values are not allowed")

    capability_doc = _load(root / RUNTIME_CAPABILITIES)
    known = {item["capability_id"]: item for item in capability_doc["capabilities"]}
    adapters = {
        subject["subject_id"].removeprefix("adapter:"): subject
        for subject in registry["subjects"]
        if subject["subject_kind"] == "EXECUTION_ADAPTER"
    }
    for subject in registry["subjects"]:
        unknown = sorted(set(subject["capability_refs"]) - set(known))
        if unknown:
            raise ValueError(f"{subject['subject_id']} references unknown capabilities: {unknown}")
        if subject["subject_kind"] == "HUMAN_AUTHORITY":
            if subject["capability_refs"] or subject["execution_profile"]["dispatch_eligibility"] != "NOT_APPLICABLE":
                raise ValueError("Human authority subjects must not be invokable")
        if subject["execution_profile"]["qualification_status"] == "QUALIFIED" and not subject["execution_profile"]["qualification_evidence"]:
            raise ValueError(f"{subject['subject_id']} cannot be QUALIFIED without evidence")

    for adapter_id, subject in adapters.items():
        expected = sorted(
            item["capability_id"] for item in capability_doc["capabilities"]
            if item["adapter_id"] == adapter_id
        )
        if subject["capability_refs"] != expected:
            raise ValueError(f"Adapter {adapter_id} capability references differ from the canonical runtime registry")

    plugin_subjects = [
        subject for subject in registry["subjects"]
        if subject["subject_kind"] == "PLUGIN_SPECIALIST"
    ]
    catalog = _load(root / PLUGIN_CATALOG)
    if len(plugin_subjects) != catalog["expected_plugin_count"]:
        raise ValueError("Plugin subject count differs from catalog expected_plugin_count")

    if compare_sources and registry != build_registry(root):
        raise ValueError(
            "Registry projection differs from canonical source inputs. Regenerate and review the diff."
        )

    return {
        "plugin_subjects": len(plugin_subjects),
        "execution_adapters": len(adapters),
        "runtime_capabilities": len(known),
        "pending_descriptor_records": len(registry["pending_descriptor_records"]),
    }


def validate():
    return validate_registry_data(_load(OUTPUT))


def main() -> int:
    try:
        counts = validate()
    except (KeyError, TypeError, ValueError) as exc:
        print(f"HSO Agent Registry validation failed: {exc}", file=sys.stderr)
        return 1
    print(
        "HSO Agent Registry PASS: "
        f"{counts['plugin_subjects']} plugin identities; "
        f"{counts['execution_adapters']} adapters; "
        f"{counts['runtime_capabilities']} runtime capabilities; "
        f"{counts['pending_descriptor_records']} pending descriptor records. "
        "No capability qualification or permission grant was created."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
