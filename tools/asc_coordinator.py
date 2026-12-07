#!/usr/bin/env python3
"""HSO Autonomous Specialist Coordination v0.1.0: governed, plan-only routing."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

try:
    from tools import hso_super_orchestrator as hso
except ImportError:  # Support direct execution from the tools directory.
    import hso_super_orchestrator as hso


ROOT = Path(__file__).resolve().parents[1]
MISSION_SCHEMA_PATH = ROOT / "contracts" / "hso-asc-mission.schema.json"
PLAN_SCHEMA_PATH = ROOT / "contracts" / "hso-asc-plan.schema.json"
COORDINATOR_ID = "HSO.ASC-001"
COORDINATOR_VERSION = "0.1.0"

AUTHORITY_RANK = {"S0": 0, "S1": 1, "S2": 2, "S3": 3, "S4": 4, "S5": 5}
SCOPE_MINIMUM = {
    "READ_ONLY": 0,
    "SANDBOX_WRITE": 3,
    "PARENT_REPOSITORY_BRANCH_WRITE": 3,
    "CHILD_REPOSITORY_CHANGE": 3,
    "EXTERNAL_SIDE_EFFECT": 4,
    "PRODUCTION_RELEASE": 5,
}
MANDATORY_APPROVAL_SCOPES = {
    "PARENT_REPOSITORY_BRANCH_WRITE",
    "CHILD_REPOSITORY_CHANGE",
    "EXTERNAL_SIDE_EFFECT",
    "PRODUCTION_RELEASE",
}
LIMITATIONS = [
    "ASC v0.1.0 is a deterministic coordination planner; it does not invoke plugins, skills, agents, tools or external hosts.",
    "Specialist identity, catalog presence and route declaration are not proof of host activation or runtime capability.",
    "Registered capabilities are marked HOST_PROBE_REQUIRED because this planner does not run live probes.",
    "The HACP runtime remains the only execution and authorization enforcement point; this plan is not an approval receipt.",
    "Independent verification is recorded as a handoff requirement and is not performed by the coordinator.",
    "The planner does not infer task types from natural language or accept caller-supplied specialist assignments.",
]


class AscError(ValueError):
    """Invalid mission or coordination state."""


def _read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise AscError(f"Cannot read JSON from {path}: {exc}") from exc


def _canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _validate_schema(payload: Any, schema_path: Path, label: str) -> None:
    schema = _read_json(schema_path)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(payload), key=lambda item: tuple(str(part) for part in item.absolute_path))
    if errors:
        details = []
        for error in errors[:20]:
            path = ".".join(str(part) for part in error.absolute_path) or "$"
            details.append(f"{path}: {error.message}")
        raise AscError(f"{label} schema validation failed: " + "; ".join(details))


def _registry_indexes() -> tuple[
    dict[str, dict[str, Any]],
    dict[str, dict[str, Any]],
    set[str],
    dict[str, dict[str, Any]],
    dict[str, Any],
    dict[str, Any],
    dict[str, dict[str, str]],
]:
    # Read the four registries once. Route resolution, policy evaluation and the
    # recorded digests therefore refer to one in-memory snapshot.
    paths = {
        "routing_policy": hso.ROUTES_PATH,
        "runtime_capability_registry": hso.CAPABILITIES_PATH,
        "execution_policy": hso.POLICY_PATH,
        "plugin_catalog": hso.CATALOG_PATH,
    }
    loaded: dict[str, Any] = {}
    snapshot: dict[str, dict[str, str]] = {}
    for key, path in paths.items():
        try:
            raw = path.read_bytes()
            loaded[key] = json.loads(raw.decode("utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise AscError(f"Cannot load registry {path}: {exc}") from exc
        snapshot[key] = {"path": path.relative_to(ROOT).as_posix(), "sha256": _sha256_bytes(raw)}

    capabilities = loaded["runtime_capability_registry"]
    routes = loaded["routing_policy"]
    policy = loaded["execution_policy"]
    catalog = loaded["plugin_catalog"]
    cap_index = {
        item["capability_id"]: item
        for item in capabilities.get("capabilities", [])
        if isinstance(item, dict) and isinstance(item.get("capability_id"), str)
    }
    plugin_index = {
        item["plugin_key"]: item
        for item in catalog.get("plugins", [])
        if isinstance(item, dict) and isinstance(item.get("plugin_key"), str)
    }
    components = set(routes.get("control_plane_components", []))
    actions = policy.get("actions", {})
    return cap_index, actions, components, plugin_index, routes, catalog, snapshot


def _source_snapshot(registry_snapshot: dict[str, dict[str, str]]) -> dict[str, dict[str, str]]:
    sources = {
        "runtime_implementation": Path(hso.__file__).resolve(),
        "coordinator_implementation": Path(__file__).resolve(),
        "mission_contract": MISSION_SCHEMA_PATH,
        "plan_contract": PLAN_SCHEMA_PATH,
    }
    result = dict(registry_snapshot)
    for key, path in sources.items():
        try:
            raw = path.read_bytes()
        except OSError as exc:
            raise AscError(f"Cannot fingerprint source {path}: {exc}") from exc
        result[key] = {
            "path": path.relative_to(ROOT).as_posix(),
            "sha256": _sha256_bytes(raw),
        }
    return result

def _scope_digest(mission: dict[str, Any], package: dict[str, Any], route: dict[str, Any]) -> str:
    scoped = {
        "mission_id": mission["mission_id"],
        "action_authority": mission["action_authority"],
        "environment": mission["environment"],
        "evolution_intent": mission.get("evolution_intent", "VERIFY"),
        "package_id": package["package_id"],
        "task_type": package["task_type"],
        "depends_on": package["depends_on"],
        "route": {
            "rule_id": route["routing_rule"],
            "primary_owner": route["primary_owner"],
            "supporting_specialists": route["supporting_specialists"],
            "action_id": route.get("action_id"),
            "required_capabilities": route["required_capabilities"],
        },
        "write_scope": package["write_scope"],
        "target": package["target"],
        "input_artifact_refs": package["input_artifact_refs"],
        "expected_output": package["expected_output"],
        "acceptance_criteria": package["acceptance_criteria"],
        "independent_verification_required": package.get("independent_verification_required", True),
    }
    return _sha256_bytes(_canonical_json(scoped).encode("utf-8"))


def _assignment(identity: str, role: str, components: set[str], plugins: dict[str, dict[str, Any]]) -> dict[str, Any]:
    if identity in components:
        return {
            "identity": identity,
            "identity_type": "HSO_CONTROL_PLANE_COMPONENT",
            "role": role,
            "source_state": "PARENT_REPOSITORY_COMPONENT",
            "invocation_status": "NOT_ATTEMPTED",
            "assurance": "DECLARED_CONTROL_PLANE_RESPONSIBILITY",
        }
    plugin = plugins[identity]
    return {
        "identity": identity,
        "identity_type": "PLUGIN_CATALOG_IDENTITY",
        "role": role,
        "source_state": plugin.get("source_state", "UNKNOWN"),
        "source_repository_id": plugin.get("source_repository_id"),
        "source_classification": plugin.get("source_classification"),
        "declared_version": plugin.get("release_version"),
        "version_alignment_state": plugin.get("version_alignment_state"),
        "version_reconciliation_status": plugin.get("version_reconciliation_status"),
        "source_sync_status": plugin.get("source_sync_status"),
        "source_commit": plugin.get("source_commit"),
        "invocation_status": "NOT_ATTEMPTED",
        "assurance": "CATALOG_IDENTITY_ONLY_NOT_HOST_VERIFIED",
    }


def _capability_check(capability_id: str, cap_index: dict[str, dict[str, Any]]) -> tuple[dict[str, Any], list[str], list[str]]:
    entry = cap_index.get(capability_id)
    blockers: list[str] = []
    warnings: list[str] = []
    if entry is None:
        state = "NOT_REGISTERED"
        blockers.append(f"CAPABILITY_NOT_REGISTERED:{capability_id}")
        check = {
            "capability_id": capability_id,
            "registry_state": state,
            "probe_status": "NOT_RUN",
            "evidence_boundary": "NO_REGISTRY_ENTRY",
        }
    elif not entry.get("enabled", False):
        state = "DISABLED"
        blockers.append(f"CAPABILITY_DISABLED:{capability_id}")
        check = {
            "capability_id": capability_id,
            "registry_state": state,
            "adapter_id": entry.get("adapter_id"),
            "probe_status": "NOT_RUN",
            "evidence_boundary": "REGISTRY_ENTRY_ONLY",
        }
    elif entry.get("test_only", False):
        state = "TEST_ONLY"
        blockers.append(f"TEST_ONLY_CAPABILITY_NOT_ELIGIBLE:{capability_id}")
        check = {
            "capability_id": capability_id,
            "registry_state": state,
            "adapter_id": entry.get("adapter_id"),
            "probe_status": "NOT_RUN",
            "evidence_boundary": "TEST_FIXTURE_ONLY",
        }
    else:
        state = "REGISTERED_HOST_PROBE_REQUIRED"
        warnings.append(f"CAPABILITY_HOST_PROBE_NOT_RUN:{capability_id}")
        check = {
            "capability_id": capability_id,
            "registry_state": state,
            "adapter_id": entry.get("adapter_id"),
            "scope": entry.get("scope"),
            "probe_status": "NOT_RUN",
            "evidence_boundary": "REGISTRY_ENTRY_IS_NOT_LIVE_PROBE_EVIDENCE",
        }
    if entry is not None:
        metadata_fields = (
            "plugin_id", "plugin_key", "source_repository", "source_version",
            "source_commit", "remote_mcp_server_label", "remote_mcp_tool_name",
            "transport", "allowed_tools",
        )
        source_metadata = {
            key: entry[key] for key in metadata_fields
            if key in entry and entry[key] is not None
        }
        if source_metadata:
            check["source_metadata"] = source_metadata
    return check, blockers, warnings


def _evaluate_package(
    mission: dict[str, Any],
    package: dict[str, Any],
    route: dict[str, Any],
    cap_index: dict[str, dict[str, Any]],
    actions: dict[str, dict[str, Any]],
    components: set[str],
    plugins: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    package_id = package["package_id"]
    blockers: list[str] = []
    warnings: list[str] = []

    assignments = [
        _assignment(route["primary_owner"], "PRIMARY_OWNER", components, plugins)
    ]
    assignments.extend(
        _assignment(identity, "SUPPORTING_SPECIALIST", components, plugins)
        for identity in route["supporting_specialists"]
    )
    for item in assignments:
        if item["identity_type"] == "PLUGIN_CATALOG_IDENTITY":
            warnings.append(f"SPECIALIST_INVOCATION_NOT_ATTEMPTED:{item['identity']}")
    if package.get("independent_verification_required", True):
        warnings.append("INDEPENDENT_VERIFICATION_REQUIRED_BEFORE_MISSION_CLOSURE")

    capability_checks = []
    for capability_id in route["required_capabilities"]:
        check, cap_blockers, cap_warnings = _capability_check(capability_id, cap_index)
        capability_checks.append(check)
        blockers.extend(cap_blockers)
        warnings.extend(cap_warnings)

    action_id = route.get("action_id")
    action_policy = actions.get(action_id) if isinstance(action_id, str) else None
    if action_policy is None:
        blockers.append(f"ACTION_NOT_REGISTERED_IN_EXECUTION_POLICY:{action_id or 'UNSPECIFIED'}")
    else:
        minimum = action_policy.get("minimum_authority", "S5")
        if AUTHORITY_RANK[mission["action_authority"]] < AUTHORITY_RANK.get(minimum, 5):
            blockers.append(f"ACTION_AUTHORITY_INSUFFICIENT:{action_id}:{minimum}")
        allowed = action_policy.get("allowed_environments", [])
        if allowed and mission["environment"] not in allowed:
            blockers.append(f"ACTION_ENVIRONMENT_NOT_ALLOWED:{action_id}:{mission['environment']}")
        side_effect = action_policy.get("side_effect_class", "UNKNOWN")
        scope = package["write_scope"]
        if scope == "READ_ONLY":
            read_only_action = isinstance(side_effect, str) and (side_effect == "READ_ONLY" or side_effect.endswith("READ_ONLY_DATA_SCOPE"))
            if not read_only_action:
                blockers.append(f"ACTION_SCOPE_MISMATCH:READ_ONLY:{action_id}:{side_effect}")
        elif scope == "SANDBOX_WRITE":
            if mission["environment"] != "SANDBOX":
                blockers.append("SANDBOX_WRITE_REQUIRES_SANDBOX_ENVIRONMENT")
            if side_effect not in {"EPHEMERAL_SANDBOX_ONLY", "TEST_FIXTURE_ONLY"}:
                blockers.append(f"ACTION_SCOPE_MISMATCH:SANDBOX_WRITE:{action_id}:{side_effect}")
        elif scope in {"PARENT_REPOSITORY_BRANCH_WRITE", "CHILD_REPOSITORY_CHANGE", "EXTERNAL_SIDE_EFFECT", "PRODUCTION_RELEASE"}:
            blockers.append(f"EXECUTION_SCOPE_NOT_ENABLED_IN_ASC_V0_1:{scope}")
        if action_policy.get("approval_required", False):
            blockers.append(f"SCOPED_APPROVAL_REQUIRED_AT_HACP:{action_id}")
    scope = package["write_scope"]
    if scope == "SANDBOX_WRITE":
        locator = package["target"].get("locator", "")
        unsafe_locator = (
            not isinstance(locator, str)
            or not locator
            or locator.startswith("/")
            or "\\" in locator
            or "\x00" in locator
            or any(part in {".", ".."} for part in locator.split("/"))
        )
        if unsafe_locator:
            blockers.append("SANDBOX_TARGET_PATH_INVALID")
    if AUTHORITY_RANK[mission["action_authority"]] < SCOPE_MINIMUM[scope]:
        blockers.append(f"MISSION_AUTHORITY_INSUFFICIENT_FOR_SCOPE:{scope}:S{SCOPE_MINIMUM[scope]}")
    if scope in MANDATORY_APPROVAL_SCOPES:
        blockers.append(f"GOV01_APPROVAL_REQUIRED_FOR_SCOPE:{scope}")

    # A caller cannot make an approval decision inside an ASC mission. HACP rechecks
    # the immutable Action Contract and verifies any approval receipt at dispatch time.
    for key in ("approval_status", "approval_reference", "approval_receipt", "dispatch", "invoke"):
        if key in package:
            blockers.append(f"FORBIDDEN_CALLER_CONTROL_FIELD:{key}")

    return {
        "package_id": package_id,
        "task_type": package["task_type"],
        "depends_on": package["depends_on"],
        "write_scope": scope,
        "target": package["target"],
        "route": {
            "rule_id": route["routing_rule"],
            "primary_owner": route["primary_owner"],
            "supporting_specialists": route["supporting_specialists"],
            "action_id": action_id,
            "required_capabilities": route["required_capabilities"],
            "invocation_boundary": route["invocation_boundary"],
        },
        "specialist_assignments": assignments,
        "capability_checks": capability_checks,
        "scope_digest": _scope_digest(mission, package, route),
        "execution_gate": "BLOCKED" if blockers else "HOST_PROBE_REQUIRED",
        "dispatch_status": "NOT_ATTEMPTED",
        "blockers": sorted(set(blockers)),
        "warnings": sorted(set(warnings)),
        "handoff_contract": {
            "input_artifact_refs": package["input_artifact_refs"],
            "expected_output": package["expected_output"],
            "acceptance_criteria": package["acceptance_criteria"],
            "primary_owner": route["primary_owner"],
            "supporting_specialists": route["supporting_specialists"],
            "independent_verification_required": package.get("independent_verification_required", True),
            "verification_status": (
                "REQUIRED_NOT_PERFORMED"
                if package.get("independent_verification_required", True)
                else "NOT_REQUIRED_BY_MISSION"
            ),
            "target": package["target"],
        },
    }


def _coordination_waves(packages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    pending = {item["package_id"]: list(item["depends_on"]) for item in packages}
    completed: set[str] = set()
    waves: list[dict[str, Any]] = []
    wave_number = 1
    input_order = [item["package_id"] for item in packages]
    while pending:
        ready = [
            package_id for package_id in input_order
            if package_id in pending and set(pending[package_id]).issubset(completed)
        ]
        if not ready:
            raise AscError("Dependency cycle detected while building coordination waves")
        waves.append({"wave": wave_number, "package_ids": ready})
        completed.update(ready)
        for package_id in ready:
            pending.pop(package_id)
        wave_number += 1
    return waves


def build_coordination_plan(mission: dict[str, Any]) -> dict[str, Any]:
    _validate_schema(mission, MISSION_SCHEMA_PATH, "Mission")
    cap_index, actions, components, plugins, routes, catalog, registry_snapshot = _registry_indexes()

    raw_packages = mission["work_packages"]
    by_id: dict[str, dict[str, Any]] = {}
    for package in raw_packages:
        package_id = package["package_id"]
        if package_id in by_id:
            raise AscError(f"Duplicate package_id: {package_id}")
        by_id[package_id] = package
    for package in raw_packages:
        for dependency in package["depends_on"]:
            if dependency not in by_id:
                raise AscError(f"{package['package_id']}: unknown dependency {dependency}")

    ordered_ids = hso.topological_order([
        {"package_id": item["package_id"], "depends_on": item["depends_on"]}
        for item in raw_packages
    ])
    raw_by_id = {item["package_id"]: item for item in raw_packages}

    built: dict[str, dict[str, Any]] = {}
    blocked_reasons: list[dict[str, str]] = []
    for package_id in ordered_ids:
        package = raw_by_id[package_id]
        route = hso.resolve_route(package["task_type"], routes, catalog)
        result = _evaluate_package(mission, package, route, cap_index, actions, components, plugins)
        result["route"]["decision_rationale"] = routes["task_types"][package["task_type"]].get("decision_rationale")
        for dependency in package["depends_on"]:
            upstream = built[dependency]
            if upstream["execution_gate"] == "BLOCKED":
                result["blockers"].append(f"DEPENDENCY_BLOCKED:{dependency}")
            elif upstream["execution_gate"] == "HOST_PROBE_REQUIRED":
                result["warnings"].append(f"DEPENDENCY_HOST_PROBE_REQUIRED:{dependency}")
        result["blockers"] = sorted(set(result["blockers"]))
        result["warnings"] = sorted(set(result["warnings"]))
        result["execution_gate"] = "BLOCKED" if result["blockers"] else "HOST_PROBE_REQUIRED"
        built[package_id] = result
        blocked_reasons.extend(
            {"package_id": package_id, "reason": reason}
            for reason in result["blockers"]
        )

    # Preserve the deterministic topological order in the result, not caller order.
    ordered_results = [built[package_id] for package_id in ordered_ids]
    has_blockers = any(item["execution_gate"] == "BLOCKED" for item in ordered_results)
    plan = {
        "schema_version": "1.0.0",
        "coordination_id": f"ASC-{mission['mission_id']}",
        "mission_id": mission["mission_id"],
        "objective": mission["objective"],
        "requested_by": mission["requested_by"],
        "action_authority": mission["action_authority"],
        "environment": mission["environment"],
        "evolution_intent": mission.get("evolution_intent", "VERIFY"),
        "coordinator_component_id": COORDINATOR_ID,
        "coordinator_version": COORDINATOR_VERSION,
        "mode": "PLAN_ONLY",
        "disposition": "PLAN_VALIDATED_WITH_BLOCKERS" if has_blockers else "PLAN_VALIDATED_HOST_PROBE_REQUIRED",
        "dispatch_status": "NOT_ATTEMPTED",
        "authorization_status": "NOT_GRANTED",
        "authority_assurance": "DECLARED_ONLY_HACP_RECHECK_REQUIRED",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "mission_digest": _sha256_bytes(_canonical_json(mission).encode("utf-8")),
        "source_snapshot": _source_snapshot(registry_snapshot),
        "coordination_waves": _coordination_waves(raw_packages),
        "work_packages": ordered_results,
        "blocked_reasons": blocked_reasons,
        "limitations": LIMITATIONS,
    }
    _validate_schema(plan, PLAN_SCHEMA_PATH, "Coordination plan")
    return plan


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build an evidence-labelled, plan-only HSO specialist coordination plan."
    )
    parser.add_argument("mission", type=Path, help="Mission JSON conforming to hso-asc-mission.schema.json")
    parser.add_argument("--output", type=Path, help="Write the plan to a separate JSON file")
    args = parser.parse_args(argv)
    try:
        mission = _read_json(args.mission)
        result = build_coordination_plan(mission)
        rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
        if args.output:
            if args.output.resolve() == args.mission.resolve():
                raise AscError("Output path must not overwrite the mission input")
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(rendered, encoding="utf-8")
        else:
            sys.stdout.write(rendered)
        return 0
    except (AscError, hso.RuntimeErrorBase, OSError, KeyError, TypeError) as exc:
        print(f"ASC ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
