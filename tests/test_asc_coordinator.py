"""Regression tests for the HSO Autonomous Specialist Coordination planner."""
from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import asc_coordinator as asc
from tools import hso_super_orchestrator as hso


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "asc-mission.example.json"


def mission_with(*packages, authority="S3", environment="SANDBOX"):
    return {
        "schema_version": "1.0.0",
        "mission_id": "ASC-TEST-MISSION",
        "objective": "Test a bounded specialist coordination mission.",
        "requested_by": "test-actor",
        "action_authority": authority,
        "environment": environment,
        "success_criteria": ["Return an evidence-labelled plan without dispatch."],
        "work_packages": list(packages),
    }


def artifact_create(package_id="WP-CREATE", depends_on=None, scope="SANDBOX_WRITE"):
    return {
        "package_id": package_id,
        "task_type": "artifact.create",
        "depends_on": list(depends_on or []),
        "write_scope": scope,
        "input_artifact_refs": ["test://input/source.json"],
        "target": {"target_type": "ARTIFACT", "locator": f"artifacts/{package_id}.json"},
        "expected_output": "A sandbox artifact.",
        "acceptance_criteria": ["The artifact is isolated and digest-verifiable."],
        "independent_verification_required": True,
    }


def artifact_verify(package_id="WP-VERIFY", depends_on=None):
    return {
        "package_id": package_id,
        "task_type": "artifact.verify",
        "depends_on": list(depends_on or []),
        "write_scope": "READ_ONLY",
        "input_artifact_refs": ["test://input/expected-digest.json"],
        "target": {"target_type": "ARTIFACT", "locator": f"artifacts/{package_id}.json"},
        "expected_output": "An independent verification receipt.",
        "acceptance_criteria": ["Observed digest matches expected digest."],
        "independent_verification_required": True,
    }


class AscCoordinatorTests(unittest.TestCase):
    def test_example_builds_a_blocked_plan_without_invoking_specialists(self):
        mission = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        plan = asc.build_coordination_plan(mission)
        self.assertEqual(plan["mode"], "PLAN_ONLY")
        self.assertEqual(plan["dispatch_status"], "NOT_ATTEMPTED")
        self.assertEqual(plan["authorization_status"], "NOT_GRANTED")
        self.assertEqual(plan["authority_assurance"], "DECLARED_ONLY_HACP_RECHECK_REQUIRED")
        self.assertEqual(plan["disposition"], "PLAN_VALIDATED_WITH_BLOCKERS")
        engineering = next(item for item in plan["work_packages"] if item["package_id"] == "WP-ENGINEERING-METHOD")
        self.assertEqual(engineering["route"]["primary_owner"], "ponytail-engineering-optimizer")
        self.assertEqual(
            engineering["route"]["supporting_specialists"],
            ["skill-developer-orchestrator", "evaluator-team"],
        )
        self.assertTrue(any("CAPABILITY_NOT_REGISTERED:plugin.skill.invoke" in item["blockers"]
                            for item in plan["work_packages"]))
        self.assertTrue(all(item["dispatch_status"] == "NOT_ATTEMPTED" for item in plan["work_packages"]))

    def test_internal_artifact_route_uses_existing_hso_owners_and_probe_gate(self):
        plan = asc.build_coordination_plan(mission_with(
            artifact_create(), artifact_verify(depends_on=["WP-CREATE"])
        ))
        create, verify = plan["work_packages"]
        self.assertEqual(create["route"]["primary_owner"], "HSO.CP-05")
        self.assertEqual(create["route"]["supporting_specialists"], ["HSO.CP-07"])
        self.assertEqual(verify["route"]["primary_owner"], "HSO.CP-07")
        self.assertEqual(create["execution_gate"], "HOST_PROBE_REQUIRED")
        self.assertTrue(all(check["probe_status"] == "NOT_RUN" for check in create["capability_checks"]))
        self.assertEqual(plan["disposition"], "PLAN_VALIDATED_HOST_PROBE_REQUIRED")

    def test_plan_never_calls_live_capability_probe(self):
        mission = mission_with(artifact_create())
        with patch.object(asc.hso, "discover_capabilities", side_effect=AssertionError("probe must not run")):
            plan = asc.build_coordination_plan(mission)
        self.assertEqual(plan["dispatch_status"], "NOT_ATTEMPTED")

    def test_plugin_catalog_identity_is_not_host_invocation_evidence(self):
        mission = mission_with({
            "package_id": "WP-ENGINEERING",
            "task_type": "plugin.engineering_method",
            "depends_on": [],
            "write_scope": "READ_ONLY",
            "input_artifact_refs": ["github://repo/main"],
            "target": {"target_type": "REPOSITORY", "repository": "owner/repo",
                       "branch": "main", "base_sha": "a" * 40},
            "expected_output": "Engineering dossier.",
            "acceptance_criteria": ["A bounded engineering dossier is produced."],
        })
        package = asc.build_coordination_plan(mission)["work_packages"][0]
        identities = {item["identity"]: item for item in package["specialist_assignments"]}
        self.assertEqual(identities["ponytail-engineering-optimizer"]["source_state"], "pending_repository")
        self.assertEqual(identities["ponytail-engineering-optimizer"]["invocation_status"], "NOT_ATTEMPTED")
        self.assertEqual(identities["evaluator-team"]["assurance"], "CATALOG_IDENTITY_ONLY_NOT_HOST_VERIFIED")
        self.assertEqual(identities["ponytail-engineering-optimizer"]["version_alignment_state"], "PLATFORM_ONLY_SOURCE_NOT_IDENTIFIED")
        self.assertIsNone(identities["ponytail-engineering-optimizer"]["source_repository_id"])

    def test_missing_generic_plugin_adapter_blocks_dispatch_readiness(self):
        mission = mission_with({
            "package_id": "WP-FORENSICS",
            "task_type": "plugin.forensic_audit",
            "depends_on": [],
            "write_scope": "READ_ONLY",
            "input_artifact_refs": ["github://repo/main"],
            "target": {"target_type": "REPOSITORY", "repository": "owner/repo",
                       "branch": "main", "base_sha": "b" * 40},
            "expected_output": "Forensic dossier.",
            "acceptance_criteria": ["Source and host claims are evidence-labelled."],
        })
        package = asc.build_coordination_plan(mission)["work_packages"][0]
        self.assertIn("CAPABILITY_NOT_REGISTERED:plugin.skill.invoke", package["blockers"])
        self.assertIn("ACTION_NOT_REGISTERED_IN_EXECUTION_POLICY:plugin.skill.invoke", package["blockers"])

    def test_p0_registered_host_capability_still_requires_probe_and_hacp_approval(self):
        mission = mission_with({
            "package_id": "WP-P0",
            "task_type": "plugin.skill_analyzer_p0_pilot",
            "depends_on": [],
            "write_scope": "READ_ONLY",
            "input_artifact_refs": ["test://synthetic-case"],
            "target": {"target_type": "ARTIFACT", "locator": "synthetic/case.json"},
            "expected_output": "A scoped analysis result.",
            "acceptance_criteria": ["The exact pinned host/tool invocation is independently receipted."],
        }, authority="S4")
        package = asc.build_coordination_plan(mission)["work_packages"][0]
        self.assertEqual(package["capability_checks"][0]["registry_state"], "REGISTERED_HOST_PROBE_REQUIRED")
        self.assertEqual(package["capability_checks"][0]["source_metadata"]["source_commit"], "c469af7977c9bf6dcb3f5ab7b085a6de20d87004")
        self.assertIn("SCOPED_APPROVAL_REQUIRED_AT_HACP:plugin.skill.invoke.remote-mcp.skill-analyzer",
                      package["blockers"])
        self.assertEqual(package["dispatch_status"], "NOT_ATTEMPTED")

    def test_unknown_task_type_is_rejected_not_guessed(self):
        mission = mission_with({
            "package_id": "WP-UNKNOWN", "task_type": "plugin.guess_from_prompt",
            "depends_on": [], "write_scope": "READ_ONLY", "input_artifact_refs": [],
            "target": {"target_type": "NONE"}, "expected_output": "x",
            "acceptance_criteria": ["x"],
        })
        with self.assertRaises(hso.PolicyDenied):
            asc.build_coordination_plan(mission)

    def test_duplicate_work_package_ids_are_rejected(self):
        package = artifact_create()
        duplicate = copy.deepcopy(package)
        with self.assertRaisesRegex(asc.AscError, "Duplicate package_id"):
            asc.build_coordination_plan(mission_with(package, duplicate))

    def test_unknown_dependency_is_rejected(self):
        package = artifact_create(depends_on=["WP-MISSING"])
        with self.assertRaisesRegex(asc.AscError, "unknown dependency"):
            asc.build_coordination_plan(mission_with(package))

    def test_dependency_cycle_is_rejected(self):
        first = artifact_create("WP-A", ["WP-B"])
        second = artifact_verify("WP-B", ["WP-A"])
        with self.assertRaises(hso.RuntimeErrorBase):
            asc.build_coordination_plan(mission_with(first, second))

    def test_parallel_waves_are_stable_and_dependencies_are_respected(self):
        create = artifact_create()
        verify_a = artifact_verify("WP-VERIFY-A", ["WP-CREATE"])
        verify_b = artifact_verify("WP-VERIFY-B", ["WP-CREATE"])
        plan = asc.build_coordination_plan(mission_with(create, verify_a, verify_b))
        self.assertEqual(plan["coordination_waves"], [
            {"wave": 1, "package_ids": ["WP-CREATE"]},
            {"wave": 2, "package_ids": ["WP-VERIFY-A", "WP-VERIFY-B"]},
        ])

    def test_blocked_dependency_propagates_to_downstream_work(self):
        missing_host = {
            "package_id": "WP-PLUGIN", "task_type": "plugin.forensic_audit",
            "depends_on": [], "write_scope": "READ_ONLY", "input_artifact_refs": [],
            "target": {"target_type": "NONE"}, "expected_output": "A forensic result.",
            "acceptance_criteria": ["The plugin route is declared."],
        }
        downstream = artifact_create("WP-DOWNSTREAM", ["WP-PLUGIN"])
        plan = asc.build_coordination_plan(mission_with(missing_host, downstream))
        result = next(item for item in plan["work_packages"] if item["package_id"] == "WP-DOWNSTREAM")
        self.assertIn("DEPENDENCY_BLOCKED:WP-PLUGIN", result["blockers"])
        self.assertEqual(result["execution_gate"], "BLOCKED")

    def test_authority_floor_is_checked_separately_from_capability(self):
        plan = asc.build_coordination_plan(mission_with(artifact_create(), authority="S2"))
        package = plan["work_packages"][0]
        self.assertIn("ACTION_AUTHORITY_INSUFFICIENT:sandbox.write_text:S3", package["blockers"])
        self.assertIn("MISSION_AUTHORITY_INSUFFICIENT_FOR_SCOPE:SANDBOX_WRITE:S3", package["blockers"])

    def test_sandbox_target_rejects_path_traversal(self):
        package = artifact_create()
        package["target"]["locator"] = "artifacts/../../outside.txt"
        plan = asc.build_coordination_plan(mission_with(package))
        self.assertIn("SANDBOX_TARGET_PATH_INVALID", plan["work_packages"][0]["blockers"])

    def test_parent_repository_branch_write_requires_gov01_even_when_requested_by_label_says_gov01(self):
        package = artifact_create()
        package["write_scope"] = "PARENT_REPOSITORY_BRANCH_WRITE"
        package["target"] = {
            "target_type": "REPOSITORY",
            "repository": "owner/repo",
            "branch": "feature/asc",
            "base_sha": "a" * 40,
            "head_sha": "b" * 40,
        }
        mission = mission_with(package, authority="S5")
        mission["requested_by"] = "GOV-01"
        plan = asc.build_coordination_plan(mission)
        blockers = plan["work_packages"][0]["blockers"]
        self.assertIn(
            "GOV01_APPROVAL_REQUIRED_FOR_SCOPE:PARENT_REPOSITORY_BRANCH_WRITE",
            blockers,
        )
        self.assertEqual(plan["dispatch_status"], "NOT_ATTEMPTED")

    def test_sandbox_scope_cannot_be_planned_for_production(self):
        plan = asc.build_coordination_plan(mission_with(artifact_create(), authority="S5", environment="PRODUCTION"))
        package = plan["work_packages"][0]
        self.assertIn("ACTION_ENVIRONMENT_NOT_ALLOWED:sandbox.write_text:PRODUCTION", package["blockers"])
        self.assertIn("SANDBOX_WRITE_REQUIRES_SANDBOX_ENVIRONMENT", package["blockers"])

    def test_read_only_declaration_cannot_hide_a_write_action(self):
        plan = asc.build_coordination_plan(mission_with(artifact_create(scope="READ_ONLY")))
        self.assertTrue(any(reason.startswith("ACTION_SCOPE_MISMATCH:READ_ONLY:sandbox.write_text")
                            for reason in plan["work_packages"][0]["blockers"]))

    def test_mission_schema_rejects_caller_supplied_owner_and_approval(self):
        package = artifact_create()
        package["primary_owner"] = "attacker-selected-agent"
        package["approval_status"] = "APPROVED"
        with self.assertRaises(asc.AscError):
            asc.build_coordination_plan(mission_with(package))

    def test_repository_write_requires_exact_repository_baseline(self):
        package = artifact_create()
        package["write_scope"] = "PARENT_REPOSITORY_BRANCH_WRITE"
        package["target"] = {"target_type": "REPOSITORY", "repository": "owner/repo", "branch": "main"}
        with self.assertRaises(asc.AscError):
            asc.build_coordination_plan(mission_with(package, authority="S5"))

    def test_repository_write_requires_exact_base_and_head_sha(self):
        package = artifact_create()
        package["write_scope"] = "PARENT_REPOSITORY_BRANCH_WRITE"
        package["target"] = {
            "target_type": "REPOSITORY",
            "repository": "owner/repo",
            "branch": "feature/change",
            "base_sha": "a" * 40,
        }
        with self.assertRaises(asc.AscError):
            asc.build_coordination_plan(mission_with(package, authority="S5"))

    def test_scope_digest_and_registry_snapshot_are_present(self):
        plan = asc.build_coordination_plan(mission_with(artifact_create()))
        self.assertEqual(len(plan["mission_digest"]), 64)
        self.assertEqual(len(plan["work_packages"][0]["scope_digest"]), 64)
        self.assertEqual(set(plan["source_snapshot"]), {
            "routing_policy", "runtime_capability_registry", "execution_policy",
            "plugin_catalog", "runtime_implementation", "coordinator_implementation",
            "mission_contract", "plan_contract",
        })
        self.assertTrue(all(len(item["sha256"]) == 64 for item in plan["source_snapshot"].values()))

    def test_independent_verification_is_a_closure_requirement_not_a_claim(self):
        plan = asc.build_coordination_plan(mission_with(artifact_create()))
        contract = plan["work_packages"][0]["handoff_contract"]
        self.assertTrue(contract["independent_verification_required"])
        self.assertEqual(contract["verification_status"], "REQUIRED_NOT_PERFORMED")
        self.assertIn("INDEPENDENT_VERIFICATION_REQUIRED_BEFORE_MISSION_CLOSURE",
                      plan["work_packages"][0]["warnings"])


if __name__ == "__main__":
    unittest.main()
