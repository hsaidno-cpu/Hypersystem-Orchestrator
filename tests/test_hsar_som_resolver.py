import hashlib
import hmac
import unittest
import tempfile
from unittest.mock import patch
from pathlib import Path
from datetime import datetime, timezone

from tools import hsar_som_resolver as som
from tools.hsar_som_assurance import canonical, digest, wilson_lower_bound
from tools.hsar_som_audit import record_context_reference, verify_receipt

AUDIT_DIR = tempfile.TemporaryDirectory(prefix="hsar-som-audit-tests-")
AUDIT_PATH = Path(AUDIT_DIR.name) / "hso-audit.jsonl"

KEYS = {
    "ci-source-verifier": {
        "secret": "source-test-key-not-for-runtime",
        "allowed_evidence_types": ["source_snapshot"]
    },
    "ci-performance-verifier-1": {
        "secret": "performance-test-key-one-not-for-runtime",
        "allowed_evidence_types": ["benchmark", "unit_test", "integration_test", "host_invocation"]
    },
    "ci-performance-verifier-2": {
        "secret": "performance-test-key-two-not-for-runtime",
        "allowed_evidence_types": ["benchmark", "unit_test", "integration_test", "host_invocation"]
    },
    "ci-decision-signer": {
        "secret": "decision-test-key-not-for-runtime",
        "allowed_evidence_types": ["decision_receipt"]
    }
}
NOW = datetime(2026, 12, 1, 6, 0, tzinfo=timezone.utc)
PROFILE = "general-profile-v1"

def reseal(item, key_id=None):
    if key_id is None:
        if item["evidence_type"] == "source_snapshot":
            key_id = "ci-source-verifier"
        else:
            run_id = item.get("evaluation", {}).get("run_id")
            key_id = "ci-performance-verifier-1" if run_id == "run-1" else "ci-performance-verifier-2"
    item["key_id"] = key_id
    payload = {k: v for k, v in item.items() if k not in {"evidence_digest", "signature"}}
    secret = KEYS[key_id]["secret"]
    item["evidence_digest"] = digest(payload)
    item["signature"] = hmac.new(
        secret.encode(),
        canonical({**payload, "evidence_digest": item["evidence_digest"]}).encode(),
        hashlib.sha256
    ).hexdigest()
    return item

def source_binding(component_id):
    suffix = hashlib.sha256(component_id.encode()).hexdigest()
    return {
        "canonical_repository": f"https://github.com/example/{component_id}",
        "package_version": "1.0.0",
        "commit_sha": suffix[:40],
        "source_path": "skills/capability/SKILL.md",
        "blob_sha": hashlib.sha1(component_id.encode()).hexdigest(),
        "package_digest": suffix
    }

def signed(item):
    return reseal(dict(item))

def graph():
    components = [
        ("A", "Data Superhead", "superhead", ["data"], ["research_lead"],
         [("statistics", 5)]),
        ("B", "Engineering Superhead", "superhead", ["engineering"], ["technical_lead"],
         [("api_design", 5)]),
        ("C", "Specialist Skill", "skill", ["data", "engineering"], ["integrator"],
         [("statistics", 5), ("api_design", 4)])
    ]
    result = {"schema_version": "1.1.0", "graph_revision": "fixture-1",
              "components": [], "edges": [], "evidence_records": []}
    for component_id, name, kind, domains, roles, capabilities in components:
        component = {
            "component_id": component_id, "display_name": name, "entity_type": kind,
            "status": "active", "availability": "available", "domain_tags": domains,
            "supported_roles": roles, "capabilities": []
        }
        for capability_id, proficiency in capabilities:
            binding = source_binding(component_id + "-" + capability_id)
            source_digest = digest(binding)
            source_id = f"source:{component_id}:{capability_id}"
            component["capabilities"].append({
                "capability_id": capability_id, "proficiency": proficiency,
                "claim_state": "CAPABILITY_CLAIMED", "source_binding": binding,
                "evidence_refs": [source_id, f"eval1:{component_id}:{capability_id}",
                                  f"eval2:{component_id}:{capability_id}"]
            })
            result["evidence_records"].append(signed({
                "evidence_id": source_id, "component_id": component_id,
                "capability_id": capability_id, "evidence_type": "source_snapshot",
                "outcome": "PASS", "observed_at": "2026-12-01T05:00:00Z",
                "expires_at": "2027-01-01T00:00:00Z", "source_binding": binding,
                "source_binding_digest": source_digest
            }))
            for run_index in (1, 2):
                result["evidence_records"].append(signed({
                    "evidence_id": f"eval{run_index}:{component_id}:{capability_id}",
                    "component_id": component_id, "capability_id": capability_id,
                    "evidence_type": "benchmark", "outcome": "PASS",
                    "observed_at": "2026-12-01T05:10:00Z",
                    "expires_at": "2027-01-01T00:00:00Z",
                    "source_binding_digest": source_digest,
                    "evaluation": {
                        "run_id": f"run-{run_index}", "suite_id": "suite-v1",
                        "evaluator_id": f"evaluator-{run_index}", "evaluator_version": "2.0.0",
                        "evaluation_profile": PROFILE, "dataset_digest": hashlib.sha256(b"dataset-v1").hexdigest(),
                        "sample_size": 10, "success_count": 10
                    }
                }))
        result["components"].append(component)
    result["edges"] = [{
        "source_component_id": "A", "target_component_id": "C",
        "relation_type": "overlaps_with", "capability_ids": ["statistics"]
    }]
    return result

def task(capability="statistics", domain="data", risk="low", priority="normal"):
    return {
        "task_id": "T-1", "task_revision": "r1", "context_revision": "ctx-1",
        "scope_digest": "a" * 64, "title": "Test task", "priority": priority,
        "risk_level": risk, "complexity": 2,
        "required_capabilities": [{"capability_id": capability, "weight": 1.0, "min_proficiency": 3}],
        "required_domains": [domain], "desired_roles": ["integrator"],
        "evaluation_profile": PROFILE, "governance_policy_ref": "GOV-REF-1"
    }

def resolve(data, task_data, previous=None, handoff_data=None, previous_context=None, audit_path=None):
    return som.resolve(
        data, task_data, previous, handoff_data,
        trusted_keys=KEYS, now=NOW,
        previous_context=previous_context, audit_ledger_path=audit_path
    )

def handoff(previous, task_data):
    refs = [
        ("work:done", "work"), ("work:pending", "work"),
        ("risk:1", "risk"), ("decision:1", "decision"),
        ("artifact:1", "artifact"), ("approval:unchanged", "approval_state")
    ]
    manifest = []
    for reference_id, reference_type in refs:
        payload = {
            "reference_id": reference_id,
            "reference_type": reference_type,
            "state": "RECONCILED",
            "revision": "r1"
        }
        manifest.append(record_context_reference(AUDIT_PATH, reference_id, reference_type, payload))
    return {
        "previous_decision_id": previous["decision_id"],
        "task_scope_digest": task_data["scope_digest"],
        "context_revision": task_data["context_revision"],
        "transfer_reason": "Engineering phase requires API design",
        "completed_work_refs": ["work:done"], "pending_work_refs": ["work:pending"],
        "open_risk_refs": ["risk:1"], "decision_refs": ["decision:1"],
        "artifact_refs": ["artifact:1"], "approval_state_refs": ["approval:unchanged"],
        "reference_manifest": manifest
    }

class HsarSomResolverTests(unittest.TestCase):
    def test_leadership_changes_with_task_domain(self):
        data = graph()
        self.assertEqual(resolve(data, task())["leadership"]["lead_coordinator"]["component_id"], "A")
        self.assertEqual(resolve(data, task("api_design", "engineering"))["leadership"]["lead_coordinator"]["component_id"], "B")

    def test_all_entity_types_can_lead_when_best_fit(self):
        for kind in ("superhead", "orchestrator", "plugin", "skill", "subskill", "agent", "evaluator", "engineering_component"):
            data = graph()
            data["components"][1]["entity_type"] = kind
            with self.subTest(entity_type=kind):
                out = resolve(data, task("api_design", "engineering"))
                self.assertEqual(out["leadership"]["lead_coordinator"]["component_id"], "B")

    def test_skill_can_lead_on_stronger_performance_evidence(self):
        data = graph()
        target = next(c for c in data["components"] if c["component_id"] == "A")
        for item in data["evidence_records"]:
            if item["component_id"] == "A" and item.get("evaluation"):
                item["evaluation"]["success_count"] = 7
                item["outcome"] = "PASS"
                reseal(item)
        out = resolve(data, task())
        self.assertEqual(out["leadership"]["lead_coordinator"]["component_id"], "C")

    def test_claimed_capability_never_counts_toward_coverage(self):
        data = graph()
        data["evidence_records"] = []
        out = resolve(data, task())
        self.assertEqual(out["decision_status"], "NO_ELIGIBLE_LEAD")
        self.assertEqual(out["team_capability_coverage"], 0)
        self.assertFalse(out["candidate_scores"][0]["eligible"])

    def test_unknown_trust_key_fails_closed(self):
        out = som.resolve(graph(), task(), trusted_keys={}, now=NOW)
        self.assertEqual(out["decision_status"], "NO_ELIGIBLE_LEAD")

    def test_invalid_signature_fails_closed(self):
        data = graph()
        data["evidence_records"][0]["signature"] = "0" * 64
        out = resolve(data, task())
        self.assertEqual(
            next(x for x in out["capability_assurance"] if x["component_id"] == "A"
                 and x["capability_id"] == "statistics")["assurance_state"],
            "CAPABILITY_CLAIMED"
        )
        self.assertNotEqual(out["leadership"]["lead_coordinator"]["component_id"], "A")

    def test_source_version_mismatch_does_not_verify_claim(self):
        data = graph()
        source = data["evidence_records"][0]
        source["source_binding"]["package_version"] = "9.9.9"
        reseal(source)
        out = resolve(data, task())
        self.assertEqual(
            next(x for x in out["capability_assurance"] if x["component_id"] == "A"
                 and x["capability_id"] == "statistics")["assurance_state"],
            "CAPABILITY_CLAIMED"
        )
        self.assertNotEqual(out["leadership"]["lead_coordinator"]["component_id"], "A")

    def test_expired_evidence_does_not_verify_claim(self):
        data = graph()
        for item in data["evidence_records"]:
            item["expires_at"] = "2026-11-30T00:00:00Z"
            reseal(item)
        out = resolve(data, task())
        self.assertEqual(out["decision_status"], "NO_ELIGIBLE_LEAD")

    def test_source_verified_without_enough_evaluations_is_not_performance_validated(self):
        data = graph()
        data["evidence_records"] = [x for x in data["evidence_records"] if not x["evidence_id"].startswith("eval2:")]
        for component in data["components"]:
            for capability in component["capabilities"]:
                capability["evidence_refs"] = [
                    ref for ref in capability["evidence_refs"] if not ref.startswith("eval2:")
                ]
        profiles = resolve(data, task("statistics", "data", risk="low"), previous=None)["capability_assurance"]
        a = next(x for x in profiles if x["component_id"] == "A" and x["capability_id"] == "statistics")
        self.assertEqual(a["assurance_state"], "CAPABILITY_EVIDENCE_VERIFIED")
        self.assertEqual(a["performance"]["independent_run_count"], 1)

    def test_performance_profile_must_match_task(self):
        data = graph()
        out = resolve(data, {**task(), "evaluation_profile": "different-profile"})
        self.assertEqual(out["decision_status"], "NO_ELIGIBLE_LEAD")

    def test_source_attestation_cannot_use_performance_signing_key(self):
        data = graph()
        source = next(x for x in data["evidence_records"] if x["evidence_type"] == "source_snapshot")
        reseal(source, key_id="ci-performance-verifier-1")
        out = resolve(data, task())
        profile = next(x for x in out["capability_assurance"]
                       if x["component_id"] == "A" and x["capability_id"] == "statistics")
        self.assertEqual(profile["assurance_state"], "CAPABILITY_CLAIMED")
        self.assertIn("VERIFIER_KEY_SCOPE_MISMATCH", profile["failure_reasons"])

    def test_same_evaluator_identity_cannot_validate_performance(self):
        data = graph()
        for item in data["evidence_records"]:
            if item.get("evaluation"):
                item["evaluation"]["evaluator_id"] = "single-evaluator"
                reseal(item)
        out = resolve(data, task())
        profile = next(x for x in out["capability_assurance"]
                       if x["component_id"] == "A" and x["capability_id"] == "statistics")
        self.assertEqual(profile["assurance_state"], "CAPABILITY_EVIDENCE_VERIFIED")
        self.assertEqual(profile["performance"]["independent_evaluator_count"], 1)

    def test_same_evaluator_key_cannot_validate_performance(self):
        data = graph()
        for item in data["evidence_records"]:
            if item.get("evaluation"):
                reseal(item, key_id="ci-performance-verifier-1")
        out = resolve(data, task())
        profile = next(x for x in out["capability_assurance"]
                       if x["component_id"] == "A" and x["capability_id"] == "statistics")
        self.assertEqual(profile["assurance_state"], "CAPABILITY_EVIDENCE_VERIFIED")
        self.assertEqual(profile["performance"]["independent_evaluator_key_count"], 1)

    def test_wilson_bound_is_conservative(self):
        self.assertLess(wilson_lower_bound(10, 10), 1.0)
        self.assertLess(wilson_lower_bound(7, 10), wilson_lower_bound(10, 10))

    def test_overlap_triggers_collaboration_only_between_proven_participants(self):
        out = resolve(graph(), task())
        self.assertTrue(any(x["relationship"] == "overlaps_with" for x in out["collaboration_relationships"]))

    def test_complementarity_triggers_collaboration(self):
        both = task()
        both["required_capabilities"] = [
            {"capability_id": "statistics", "weight": 0.5, "min_proficiency": 3},
            {"capability_id": "api_design", "weight": 0.5, "min_proficiency": 3}
        ]
        both["required_domains"] = ["data", "engineering"]
        out = resolve(graph(), both)
        self.assertTrue(any(x["relationship"] == "complements" for x in out["collaboration_relationships"]))

    def test_risk_changes_selection_weights(self):
        low = resolve(graph(), task())
        high = resolve(graph(), task(risk="critical", priority="critical"))
        self.assertGreater(high["selection_weights"]["reliability"], low["selection_weights"]["reliability"])

    def test_incomplete_handoff_blocks_transfer_and_retains_verified_lead(self):
        previous_graph, previous_task = graph(), task()
        previous = resolve(previous_graph, previous_task, audit_path=AUDIT_PATH)
        next_task = task("api_design", "engineering")
        out = resolve(
            graph(), next_task, previous, {"previous_decision_id": previous["decision_id"]},
            previous_context={"graph": previous_graph, "task": previous_task}, audit_path=AUDIT_PATH
        )
        self.assertEqual(out["decision_status"], "TRANSFER_BLOCKED_CONTEXT_GAP")
        self.assertEqual(out["leadership"]["lead_coordinator"]["component_id"], "A")

    def test_scope_mismatched_handoff_blocks_transfer(self):
        previous_graph, previous_task = graph(), task()
        previous = resolve(previous_graph, previous_task, audit_path=AUDIT_PATH)
        next_task = task("api_design", "engineering")
        broken = handoff(previous, next_task)
        broken["task_scope_digest"] = "b" * 64
        out = resolve(
            graph(), next_task, previous, broken,
            previous_context={"graph": previous_graph, "task": previous_task}, audit_path=AUDIT_PATH
        )
        self.assertEqual(out["decision_status"], "TRANSFER_BLOCKED_CONTEXT_GAP")

    def test_complete_handoff_transfers_and_preserves_approval_refs(self):
        previous_graph, previous_task = graph(), task()
        previous = resolve(previous_graph, previous_task, audit_path=AUDIT_PATH)
        next_task = task("api_design", "engineering")
        out = resolve(
            graph(), next_task, previous, handoff(previous, next_task),
            previous_context={"graph": previous_graph, "task": previous_task}, audit_path=AUDIT_PATH
        )
        self.assertEqual(out["leadership"]["transfer_state"], "TRANSFER_VERIFIED")
        self.assertEqual(out["leadership"]["lead_coordinator"]["component_id"], "B")
        self.assertIn("approval_state_refs", out["leadership"]["transfer_record"]["carried_forward"])
        self.assertIsNotNone(out["audit_anchor"])
        self.assertEqual(out["audit_anchor"]["ledger_path"], str(AUDIT_PATH.resolve()))

    def test_previous_lead_must_still_have_current_performance_evidence(self):
        previous_graph, previous_task = graph(), task()
        previous = resolve(previous_graph, previous_task, audit_path=AUDIT_PATH)
        data = graph()
        for item in data["evidence_records"]:
            if item["component_id"] == "A":
                item["expires_at"] = "2026-11-30T00:00:00Z"
                reseal(item)
        next_task = task("api_design", "engineering")
        out = resolve(
            data, next_task, previous, handoff(previous, next_task),
            previous_context={"graph": previous_graph, "task": previous_task}, audit_path=AUDIT_PATH
        )
        self.assertEqual(out["decision_status"], "TRANSFER_BLOCKED_PREVIOUS_LEAD_UNPROVEN")
        self.assertIsNone(out["leadership"]["lead_coordinator"])

    def test_tampered_previous_receipt_cannot_authorize_handoff(self):
        previous_graph, previous_task = graph(), task()
        previous = resolve(previous_graph, previous_task, audit_path=AUDIT_PATH)
        previous["decision_status"] = "NO_ELIGIBLE_LEAD"
        next_task = task("api_design", "engineering")
        out = resolve(
            graph(), next_task, previous, handoff(previous, next_task),
            previous_context={"graph": previous_graph, "task": previous_task}, audit_path=AUDIT_PATH
        )
        self.assertEqual(out["decision_status"], "TRANSFER_BLOCKED_PREVIOUS_RECEIPT_UNVERIFIED")
        self.assertIsNone(out["leadership"]["lead_coordinator"])

    def test_unanchored_previous_receipt_cannot_authorize_handoff(self):
        previous_graph, previous_task = graph(), task()
        previous = resolve(previous_graph, previous_task)
        next_task = task("api_design", "engineering")
        out = resolve(
            graph(), next_task, previous, handoff(previous, next_task),
            previous_context={"graph": previous_graph, "task": previous_task}, audit_path=AUDIT_PATH
        )
        self.assertEqual(out["decision_status"], "TRANSFER_BLOCKED_PREVIOUS_RECEIPT_UNVERIFIED")
        self.assertIsNone(out["leadership"]["lead_coordinator"])

    def test_recomputed_digest_cannot_forge_previous_receipt(self):
        previous_graph, previous_task = graph(), task()
        previous = resolve(previous_graph, previous_task, audit_path=AUDIT_PATH)
        previous["decision_status"] = "NO_ELIGIBLE_LEAD"
        payload = {k: v for k, v in previous.items()
                   if k not in {"receipt_digest", "receipt_signature", "receipt_signing_key_id", "audit_anchor"}}
        previous["receipt_digest"] = digest(payload)
        next_task = task("api_design", "engineering")
        out = resolve(
            graph(), next_task, previous, handoff(previous, next_task),
            previous_context={"graph": previous_graph, "task": previous_task}, audit_path=AUDIT_PATH
        )
        self.assertEqual(out["decision_status"], "TRANSFER_BLOCKED_PREVIOUS_RECEIPT_UNVERIFIED")
        self.assertIsNone(out["leadership"]["lead_coordinator"])

    def test_resolver_does_not_change_execution_or_governance(self):
        out = resolve(graph(), task())
        self.assertEqual(out["governance"]["execution_authorization"], "NOT_GRANTED")
        self.assertEqual(out["governance"]["approval_state"], "UNCHANGED")
        self.assertEqual(out["governance"]["permission_state"], "UNCHANGED")

    def test_multi_role_and_co_lead_assignment(self):
        data = task()
        data["selection_policy"] = {"co_lead_margin": 1.0}
        data["desired_roles"] = ["research_lead", "integrator"]
        out = resolve(graph(), data)
        self.assertTrue(out["leadership"]["co_leads"])
        member = next(x for x in out["team_members"] if x["component_id"] == "A")
        self.assertIn("lead_orchestrator", member["assigned_roles"])
        self.assertIn("research_lead", member["assigned_roles"])

    def test_deterministic_replay(self):
        first = resolve(graph(), task())
        second = resolve(graph(), task())
        self.assertEqual(first["decision_id"], second["decision_id"])
        self.assertEqual(first, second)
        self.assertEqual(first["receipt_signing_key_id"], "ci-decision-signer")
        self.assertIsNotNone(first["receipt_signature"])
        payload = {k: v for k, v in first.items()
                   if k not in {"receipt_digest", "receipt_signature", "receipt_signing_key_id", "audit_anchor"}}
        self.assertEqual(first["receipt_digest"], digest(payload))

    def test_unknown_graph_edge_is_rejected(self):
        data = graph()
        data["edges"][0]["target_component_id"] = "MISSING"
        with self.assertRaises(som.SomError):
            resolve(data, task())


    def test_one_dangling_reference_taints_otherwise_valid_capability(self):
        data = graph()
        a = next(item for item in data["components"] if item["component_id"] == "A")
        claim = next(item for item in a["capabilities"] if item["capability_id"] == "statistics")
        claim["evidence_refs"].append("missing:forged-reference")
        out = resolve(data, task())
        profile = next(item for item in out["capability_assurance"]
                       if item["component_id"] == "A" and item["capability_id"] == "statistics")
        candidate = next(item for item in out["candidate_scores"] if item["component_id"] == "A")
        self.assertEqual(profile["assurance_state"], "CAPABILITY_CLAIMED")
        self.assertIn("UNRESOLVED_EVIDENCE_REFERENCES", profile["failure_reasons"])
        self.assertNotIn("statistics", candidate["matched_capabilities"])
        self.assertNotIn("A", [item["component_id"] for item in out["team_members"]])

    def test_duplicate_performance_run_id_taints_capability(self):
        data = graph()
        evaluations = [item for item in data["evidence_records"]
                       if item["component_id"] == "A" and item.get("evaluation")]
        evaluations[1]["evaluation"]["run_id"] = evaluations[0]["evaluation"]["run_id"]
        reseal(evaluations[1])
        out = resolve(data, task())
        profile = next(item for item in out["capability_assurance"]
                       if item["component_id"] == "A" and item["capability_id"] == "statistics")
        self.assertEqual(profile["assurance_state"], "CAPABILITY_CLAIMED")
        self.assertIn("DUPLICATE_PERFORMANCE_RUN_ID", profile["failure_reasons"])

    def test_previous_leader_must_exist_in_current_component_registry(self):
        previous_graph, previous_task = graph(), task()
        previous = resolve(previous_graph, previous_task, audit_path=AUDIT_PATH)
        current_graph = graph()
        current_graph["components"] = [
            item for item in current_graph["components"] if item["component_id"] != "A"
        ]
        current_graph["edges"] = [
            edge for edge in current_graph["edges"]
            if edge["source_component_id"] != "A" and edge["target_component_id"] != "A"
        ]
        next_task = task("api_design", "engineering")
        out = resolve(
            current_graph, next_task, previous, handoff(previous, next_task),
            previous_context={"graph": previous_graph, "task": previous_task}, audit_path=AUDIT_PATH
        )
        self.assertEqual(out["decision_status"], "TRANSFER_BLOCKED_PREVIOUS_LEADER_UNREGISTERED")
        self.assertIsNone(out["leadership"]["lead_coordinator"])

    def test_previous_graph_digest_mismatch_blocks_transfer(self):
        previous_graph, previous_task = graph(), task()
        previous = resolve(previous_graph, previous_task, audit_path=AUDIT_PATH)
        altered_graph = graph()
        altered_graph["graph_revision"] = "tampered-after-receipt"
        next_task = task("api_design", "engineering")
        out = resolve(
            graph(), next_task, previous, handoff(previous, next_task),
            previous_context={"graph": altered_graph, "task": previous_task}, audit_path=AUDIT_PATH
        )
        self.assertEqual(out["decision_status"], "TRANSFER_BLOCKED_PREVIOUS_CONTEXT_UNVERIFIED")
        self.assertIsNone(out["leadership"]["lead_coordinator"])

    def test_missing_reference_event_blocks_transfer_and_retains_verified_lead(self):
        previous_graph, previous_task = graph(), task()
        previous = resolve(previous_graph, previous_task, audit_path=AUDIT_PATH)
        next_task = task("api_design", "engineering")
        broken = handoff(previous, next_task)
        broken["reference_manifest"][0]["ledger_event_hash"] = "0" * 64
        out = resolve(
            graph(), next_task, previous, broken,
            previous_context={"graph": previous_graph, "task": previous_task}, audit_path=AUDIT_PATH
        )
        self.assertEqual(out["decision_status"], "TRANSFER_BLOCKED_REFERENCE_INTEGRITY")
        self.assertEqual(out["leadership"]["lead_coordinator"]["component_id"], "A")
        self.assertEqual(out["leadership"]["transfer_state"], "TRANSFER_BLOCKED_REFERENCE_INTEGRITY")

    def test_invalid_handoff_schema_blocks_without_assigning_next_leader(self):
        previous_graph, previous_task = graph(), task()
        previous = resolve(previous_graph, previous_task, audit_path=AUDIT_PATH)
        next_task = task("api_design", "engineering")
        invalid = handoff(previous, next_task)
        invalid["unexpected_operator_override"] = True
        out = resolve(
            graph(), next_task, previous, invalid,
            previous_context={"graph": previous_graph, "task": previous_task}, audit_path=AUDIT_PATH
        )
        self.assertEqual(out["decision_status"], "TRANSFER_BLOCKED_CONTEXT_GAP")
        self.assertEqual(out["leadership"]["lead_coordinator"]["component_id"], "A")
        self.assertNotEqual(out["leadership"]["lead_coordinator"]["component_id"], "B")

    def test_audit_append_failure_rolls_back_all_leadership_assignments(self):
        previous_graph, previous_task = graph(), task()
        previous = resolve(previous_graph, previous_task, audit_path=AUDIT_PATH)
        next_task = task("api_design", "engineering")
        with patch("tools.hsar_som_resolver.append_decision_receipt",
                   side_effect=som.SomAuditError("injected ledger outage")):
            out = resolve(
                graph(), next_task, previous, handoff(previous, next_task),
                previous_context={"graph": previous_graph, "task": previous_task}, audit_path=AUDIT_PATH
            )
        self.assertEqual(out["decision_status"], "TRANSFER_BLOCKED_AUDIT_UNAVAILABLE")
        self.assertEqual(out["leadership"]["lead_coordinator"]["component_id"], "A")
        b = next(item for item in out["team_members"] if item["component_id"] == "B")
        self.assertIn("domain_specialist", b["assigned_roles"])
        self.assertNotIn("lead_orchestrator", b["assigned_roles"])
        self.assertEqual(out["leadership"]["lead_coordinator"]["component_id"], "A")

    def test_decision_receipt_anchor_reconstructs_collaboration_trace(self):
        out = resolve(graph(), task("statistics", "data"), audit_path=AUDIT_PATH)
        verified, reason = verify_receipt(out, KEYS, AUDIT_PATH)
        self.assertTrue(verified, reason)
        self.assertTrue(out["collaboration_relationships"])
        self.assertTrue(out["audit_anchor"]["event_id"])


    def test_failed_performance_evaluation_cannot_validate_capability(self):
        data = graph()
        failed = next(item for item in data["evidence_records"]
                      if item["component_id"] == "A" and item.get("evaluation"))
        failed["outcome"] = "FAIL"
        failed["evaluation"]["success_count"] = 5
        reseal(failed)
        out = resolve(data, task())
        profile = next(item for item in out["capability_assurance"]
                       if item["component_id"] == "A" and item["capability_id"] == "statistics")
        self.assertEqual(profile["assurance_state"], "CAPABILITY_EVIDENCE_VERIFIED")
        self.assertIn("PERFORMANCE_EVALUATION_FAILED", profile["failure_reasons"])

if __name__ == "__main__":
    unittest.main()
