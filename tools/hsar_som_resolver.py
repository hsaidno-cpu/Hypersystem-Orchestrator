#!/usr/bin/env python3
"""HSAR-SOM planning resolver gated by verified capability evidence and audited handoffs."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from jsonschema import Draft202012Validator

from tools.hsar_som_assurance import assess_graph, digest, load_trusted_keys
from tools.hsar_som_audit import (
    SomAuditError,
    append_decision_receipt,
    seal_receipt,
    verify_context_reference_manifest,
    verify_receipt,
)

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "contracts" / "hsar-som.schema.json"


class SomError(ValueError):
    pass


def load(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SomError(f"cannot read JSON {path}: {exc}") from exc


def validate(value, definition, schema):
    validator = Draft202012Validator({
        "$schema": schema["$schema"],
        "$defs": schema["$defs"],
        "$ref": f"#/$defs/{definition}",
    })
    errors = sorted(validator.iter_errors(value), key=lambda e: list(e.absolute_path))
    if errors:
        first = errors[0]
        where = ".".join(map(str, first.absolute_path)) or "$"
        raise SomError(f"{definition} invalid at {where}: {first.message}")


def weights(task):
    supplied = task.get("selection_policy", {}).get("weights")
    keys = {"capability_fit", "evidence_strength", "reliability", "domain_fit", "availability"}
    if supplied:
        if set(supplied) != keys or any(v < 0 for v in supplied.values()) or abs(sum(supplied.values()) - 1.0) > 1e-6:
            raise SomError("selection_policy.weights must contain five non-negative values summing to 1")
        return supplied
    if task["risk_level"] in {"high", "critical"} or task["priority"] == "critical":
        return {"capability_fit": .35, "evidence_strength": .20, "reliability": .30, "domain_fit": .10, "availability": .05}
    if task["priority"] == "high" or task["complexity"] >= 4:
        return {"capability_fit": .42, "evidence_strength": .20, "reliability": .20, "domain_fit": .10, "availability": .08}
    return {"capability_fit": .48, "evidence_strength": .18, "reliability": .14, "domain_fit": .10, "availability": .10}


def _assurance_rank(state):
    return {
        "CAPABILITY_CLAIMED": 0,
        "CAPABILITY_EVIDENCE_VERIFIED": 1,
        "CAPABILITY_PERFORMANCE_VALIDATED": 2,
    }.get(state, 0)


def _minimum_assurance(task):
    requested = task.get("selection_policy", {}).get(
        "minimum_assurance_state", "CAPABILITY_PERFORMANCE_VALIDATED"
    )
    if task["risk_level"] in {"high", "critical"} or task["priority"] == "critical":
        return "CAPABILITY_PERFORMANCE_VALIDATED"
    if requested not in {"CAPABILITY_EVIDENCE_VERIFIED", "CAPABILITY_PERFORMANCE_VALIDATED"}:
        raise SomError("minimum_assurance_state must be CAPABILITY_EVIDENCE_VERIFIED or CAPABILITY_PERFORMANCE_VALIDATED")
    return requested


def score(component, task, assurance_index, w, minimum_state):
    caps = {c["capability_id"]: c for c in component["capabilities"]}
    requirements = task["required_capabilities"]
    total = sum(r["weight"] for r in requirements)
    covered = []
    claim_matches = []
    confidence_values, freshness_values = [], []
    for req in requirements:
        cap = caps.get(req["capability_id"])
        if not cap or cap["proficiency"] < req["min_proficiency"]:
            continue
        claim_matches.append(req["capability_id"])
        profile = assurance_index.get((component["component_id"], req["capability_id"]), {})
        state = profile.get("assurance_state", "CAPABILITY_CLAIMED")
        if _assurance_rank(state) < _assurance_rank(minimum_state):
            continue
        covered.append(req)
        perf = profile.get("performance", {})
        confidence_values.append(perf.get("wilson_lower_bound_95") or 0.0)
        freshness_values.append(profile.get("source_freshness", 0.0))
    covered_weight = sum(r["weight"] for r in covered)
    proficiency = (
        sum(r["weight"] * caps[r["capability_id"]]["proficiency"] / 5 for r in covered) / covered_weight
        if covered_weight else 0.0
    )
    capability_fit = .7 * (covered_weight / total) + .3 * proficiency if total else 0.0
    performance = sum(confidence_values) / len(confidence_values) if confidence_values else 0.0
    freshness = sum(freshness_values) / len(freshness_values) if freshness_values else 0.0
    domains = set(task.get("required_domains", []))
    domain_fit = len(domains & set(component.get("domain_tags", []))) / len(domains) if domains else .5
    availability = {"available": 1.0, "capacity_limited": .65, "unavailable": 0.0}[component["availability"]]
    breakdown = {
        "capability_fit": round(capability_fit, 6),
        "evidence_strength": round(freshness if covered else 0.0, 6),
        "reliability": round(performance, 6),
        "domain_fit": round(domain_fit, 6),
        "availability": availability,
    }
    total_score = sum(w[k] * v for k, v in breakdown.items())
    return {
        "component_id": component["component_id"],
        "display_name": component["display_name"],
        "entity_type": component["entity_type"],
        "score": round(total_score, 6),
        "score_breakdown": breakdown,
        "matched_capabilities": sorted(r["capability_id"] for r in covered),
        "claimed_capability_matches": sorted(claim_matches),
        "capability_coverage": round(covered_weight / total, 6) if total else 1.0,
        "eligible": bool(covered) and component["status"] == "active" and component["availability"] != "unavailable",
        "minimum_assurance_state": minimum_state,
        "performance_validation": {
            "evaluation_profile": task["evaluation_profile"],
            "mean_wilson_lower_bound_95": round(performance, 6) if confidence_values else None,
            "evaluated_capability_count": len(confidence_values),
        },
    }


def _decision_id(material):
    return "HSAR-SOM-" + digest(material)[:16].upper()


def _receipt_material(receipt):
    lead = receipt.get("leadership", {}).get("lead_coordinator")
    co_leads = receipt.get("leadership", {}).get("co_leads", [])
    return {
        "task_id": receipt["task_id"],
        "task_digest": receipt["task_digest"],
        "graph_digest": receipt["graph_digest"],
        "assurance_digest": receipt["capability_assurance_digest"],
        "lead": lead.get("component_id") if isinstance(lead, dict) else None,
        "co_leads": sorted(x["component_id"] for x in co_leads),
        "transfer_state": receipt["leadership"]["transfer_state"],
        "handoff_digest": receipt["handoff_digest"],
    }


def _verify_previous_context(previous, previous_context, current_graph, schema, trusted_keys, ledger_path, now):
    try:
        validate(previous, "decision_receipt", schema)
        valid_signature, signature_reason = verify_receipt(previous, trusted_keys, ledger_path)
        if not valid_signature:
            return False, signature_reason, None
        if not isinstance(previous_context, dict) or set(previous_context) != {"graph", "task"}:
            return False, "PREVIOUS_GRAPH_TASK_SNAPSHOT_REQUIRED", None
        previous_graph, previous_task = previous_context["graph"], previous_context["task"]
        validate(previous_graph, "capability_graph", schema)
        validate(previous_task, "task_context", schema)
        if digest(previous_graph) != previous.get("graph_digest"):
            return False, "PREVIOUS_GRAPH_DIGEST_MISMATCH", None
        if digest(previous_task) != previous.get("task_digest"):
            return False, "PREVIOUS_TASK_DIGEST_MISMATCH", None
        if (
            previous.get("task_id") != previous_task["task_id"]
            or previous.get("task_revision") != previous_task["task_revision"]
            or previous.get("context_revision") != previous_task["context_revision"]
            or previous.get("task_scope_digest") != previous_task["scope_digest"]
        ):
            return False, "PREVIOUS_TASK_IDENTITY_MISMATCH", None
        if previous.get("decision_id") != _decision_id(_receipt_material(previous)):
            return False, "PREVIOUS_DECISION_ID_MISMATCH", None
        previous_lead = previous.get("leadership", {}).get("lead_coordinator")
        if not isinstance(previous_lead, dict) or not isinstance(previous_lead.get("component_id"), str):
            return False, "PREVIOUS_LEADER_MISSING", None
        previous_id = previous_lead["component_id"]
        previous_components = {x["component_id"]: x for x in previous_graph["components"]}
        current_components = {x["component_id"]: x for x in current_graph["components"]}
        prior_component = previous_components.get(previous_id)
        current_component = current_components.get(previous_id)
        if prior_component is None or current_component is None or current_component["status"] != "active":
            return False, "PREVIOUS_LEADER_NOT_REGISTERED", None
        if (
            previous_lead.get("entity_type") != prior_component["entity_type"]
            or previous_lead.get("display_name") != prior_component["display_name"]
            or current_component["entity_type"] != prior_component["entity_type"]
        ):
            return False, "PREVIOUS_LEADER_IDENTITY_MISMATCH", None
        previous_assurance = assess_graph(
            previous_graph, previous_task["evaluation_profile"], trusted_keys=trusted_keys, now=now
        )["profile_index"]
        current_previous_assurance = assess_graph(
            current_graph, previous_task["evaluation_profile"], trusted_keys=trusted_keys, now=now
        )["profile_index"]
        minimum = _minimum_assurance(previous_task)
        prior_capabilities = {x["capability_id"]: x for x in prior_component["capabilities"]}
        current_capabilities = {x["capability_id"]: x for x in current_component["capabilities"]}
        proven = False
        for requirement in previous_task["required_capabilities"]:
            capability_id = requirement["capability_id"]
            old_claim = prior_capabilities.get(capability_id)
            current_claim = current_capabilities.get(capability_id)
            old_profile = previous_assurance.get((previous_id, capability_id), {})
            current_profile = current_previous_assurance.get((previous_id, capability_id), {})
            if (
                old_claim and current_claim
                and old_claim["proficiency"] >= requirement["min_proficiency"]
                and current_claim["proficiency"] >= requirement["min_proficiency"]
                and _assurance_rank(old_profile.get("assurance_state")) >= _assurance_rank(minimum)
                and _assurance_rank(current_profile.get("assurance_state")) >= _assurance_rank(minimum)
            ):
                proven = True
                break
        if not proven:
            return False, "PREVIOUS_LEADER_NO_LONGER_EVIDENCE_QUALIFIED", None
        safe_leader = {
            **previous_lead,
            "display_name": current_component["display_name"],
            "entity_type": current_component["entity_type"],
        }
        return True, "VERIFIED", safe_leader
    except (SomError, KeyError, TypeError, ValueError):
        return False, "PREVIOUS_RECEIPT_OR_CONTEXT_SCHEMA_INVALID", None


def handoff_is_complete(previous, task, handoff, schema):
    if not isinstance(handoff, dict):
        return False
    try:
        validate(handoff, "leadership_handoff", schema)
    except SomError:
        return False
    required = {
        "previous_decision_id", "task_scope_digest", "context_revision", "transfer_reason",
        "completed_work_refs", "pending_work_refs", "open_risk_refs", "decision_refs",
        "artifact_refs", "approval_state_refs", "reference_manifest",
    }
    if not isinstance(handoff, dict) or not required.issubset(handoff):
        return False
    if (
        handoff["previous_decision_id"] != previous.get("decision_id")
        or handoff["task_scope_digest"] != task["scope_digest"]
        or handoff["context_revision"] != task["context_revision"]
        or not isinstance(handoff["transfer_reason"], str)
        or not handoff["transfer_reason"].strip()
    ):
        return False
    return True


def resolve(
    graph,
    task,
    previous=None,
    handoff=None,
    schema=None,
    trusted_keys=None,
    now=None,
    previous_context=None,
    audit_ledger_path=None,
):
    schema = schema or load(SCHEMA_PATH)
    validate(graph, "capability_graph", schema)
    validate(task, "task_context", schema)
    if trusted_keys is None:
        trusted_keys = load_trusted_keys()
    components = {c["component_id"]: c for c in graph["components"]}
    if len(components) != len(graph["components"]):
        raise SomError("duplicate component_id in capability graph")
    for component in graph["components"]:
        capability_ids = [x["capability_id"] for x in component["capabilities"]]
        if len(capability_ids) != len(set(capability_ids)):
            raise SomError(f"duplicate capability_id in component {component['component_id']}")
    for edge in graph["edges"]:
        if edge["source_component_id"] not in components or edge["target_component_id"] not in components:
            raise SomError("graph edge references an unknown component")
    required_ids = [r["capability_id"] for r in task["required_capabilities"]]
    if len(required_ids) != len(set(required_ids)):
        raise SomError("duplicate required capability_id")
    try:
        assurance = assess_graph(graph, task["evaluation_profile"], trusted_keys=trusted_keys, now=now)
    except (ValueError, KeyError, TypeError) as exc:
        raise SomError(f"capability assurance failed closed: {exc}") from exc
    assurance_index = assurance["profile_index"]
    minimum_state = _minimum_assurance(task)
    w = weights(task)
    scored = [
        score(c, task, assurance_index, w, minimum_state)
        for c in graph["components"]
        if c["status"] == "active" and c["availability"] != "unavailable"
    ]
    scored.sort(key=lambda item: (-item["score"], item["component_id"]))
    eligible = [
        c for c in scored
        if c["eligible"] and c["score"] >= task.get("selection_policy", {}).get("minimum_lead_score", .25)
    ]
    team_caps = {cap for candidate in eligible for cap in candidate["matched_capabilities"]}
    missing = sorted(set(required_ids) - team_caps)
    participant_ids = {c["component_id"] for c in eligible}
    matched = {c["component_id"]: set(c["matched_capabilities"]) for c in eligible}
    pairs = {}
    explicit = {"overlaps_with", "complements", "collaborates_with", "co_leads"}
    for edge in graph["edges"]:
        relation = edge["relation_type"]
        a, b = edge["source_component_id"], edge["target_component_id"]
        if relation not in explicit or a not in participant_ids or b not in participant_ids or a == b:
            continue
        claimed_edge_caps = set(edge.get("capability_ids", []))
        if relation == "overlaps_with":
            verified_edge_caps = claimed_edge_caps & matched[a] & matched[b]
        else:
            verified_edge_caps = claimed_edge_caps & (matched[a] | matched[b])
        if claimed_edge_caps and not verified_edge_caps:
            continue
        a, b = sorted((a, b))
        pairs.setdefault((a, b, relation), set()).update(verified_edge_caps)
    ids = sorted(participant_ids)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            shared = matched[a] & matched[b]
            union = matched[a] | matched[b]
            if shared:
                pairs.setdefault((a, b, "overlaps_with"), set()).update(shared)
            if union - shared and matched[a] and matched[b]:
                pairs.setdefault((a, b, "complements"), set()).update(union - shared)
    collaboration = [{
        "source_component_id": a,
        "target_component_id": b,
        "relationship": relation,
        "capability_ids": sorted(capabilities),
        "trigger": "capability_overlap" if relation == "overlaps_with"
                   else "capability_complementarity" if relation == "complements"
                   else "explicit_relationship",
    } for (a, b, relation), capabilities in sorted(pairs.items())]

    proposed = eligible[0] if eligible else None
    active, blocked_next = proposed, None
    transfer_state, transfer_record = "NOT_REQUIRED", None
    retained_previous = None
    transfer_candidate = None

    previous_lead = previous.get("leadership", {}).get("lead_coordinator") if isinstance(previous, dict) else None
    if previous_lead and proposed and previous_lead.get("component_id") != proposed["component_id"]:
        valid_previous, previous_reason, retained_previous = _verify_previous_context(
            previous, previous_context, graph, schema, trusted_keys, audit_ledger_path, now
        )
        blocked_next = proposed
        if not valid_previous:
            transfer_state = (
                "TRANSFER_BLOCKED_PREVIOUS_LEADER_UNREGISTERED"
                if previous_reason in {"PREVIOUS_LEADER_NOT_REGISTERED", "PREVIOUS_LEADER_IDENTITY_MISMATCH"}
                else "TRANSFER_BLOCKED_PREVIOUS_LEAD_UNPROVEN"
                if previous_reason == "PREVIOUS_LEADER_NO_LONGER_EVIDENCE_QUALIFIED"
                else "TRANSFER_BLOCKED_PREVIOUS_CONTEXT_UNVERIFIED"
                if previous_reason in {"PREVIOUS_GRAPH_DIGEST_MISMATCH", "PREVIOUS_TASK_DIGEST_MISMATCH",
                                       "PREVIOUS_TASK_IDENTITY_MISMATCH", "PREVIOUS_GRAPH_TASK_SNAPSHOT_REQUIRED"}
                else "TRANSFER_BLOCKED_PREVIOUS_RECEIPT_UNVERIFIED"
            )
            active = None
        elif not handoff_is_complete(previous, task, handoff, schema):
            transfer_state = "TRANSFER_BLOCKED_CONTEXT_GAP"
            active = retained_previous
        else:
            valid_refs, reference_reason, verified_references = verify_context_reference_manifest(
                handoff, audit_ledger_path
            )
            if not valid_refs:
                transfer_state = "TRANSFER_BLOCKED_REFERENCE_INTEGRITY"
                active = retained_previous
            else:
                transfer_state = "TRANSFER_VERIFIED"
                transfer_candidate = {
                    "from_component_id": retained_previous["component_id"],
                    "to_component_id": proposed["component_id"],
                    "previous_decision_id": previous["decision_id"],
                    "transfer_reason": handoff["transfer_reason"],
                    "task_scope_digest": handoff["task_scope_digest"],
                    "context_revision": handoff["context_revision"],
                    "carried_forward": {k: handoff[k] for k in (
                        "completed_work_refs", "pending_work_refs", "open_risk_refs",
                        "decision_refs", "artifact_refs", "approval_state_refs"
                    )},
                    "verified_reference_records": verified_references,
                    "reference_verification": reference_reason,
                }
                active = proposed

    is_blocked = transfer_state.startswith("TRANSFER_BLOCKED_")
    margin = task.get("selection_policy", {}).get("co_lead_margin", .025)
    co_leads = [
        c for c in eligible[1:] if proposed and proposed["score"] - c["score"] <= margin
    ] if proposed and not is_blocked else []
    graph_hash, task_hash = digest(graph), digest(task)
    handoff_hash = digest(handoff) if handoff is not None else None
    assurance_hash = digest(assurance["profiles"])

    def build_result(state, leader, next_leader, transfer, co_lead_list):
        lead_id_for_receipt = leader["component_id"] if leader else None
        co_ids_for_receipt = sorted(x["component_id"] for x in co_lead_list)
        material = {
            "task_id": task["task_id"],
            "task_digest": task_hash,
            "graph_digest": graph_hash,
            "assurance_digest": assurance_hash,
            "lead": lead_id_for_receipt,
            "co_leads": co_ids_for_receipt,
            "transfer_state": state,
            "handoff_digest": handoff_hash,
        }
        missing_status = "READY_WITH_COVERAGE_GAPS" if missing else "READY"
        status = state if state.startswith("TRANSFER_BLOCKED_") else (
            missing_status if leader else "NO_ELIGIBLE_LEAD"
        )
        leader_id = leader["component_id"] if leader else None
        co_ids = set(co_ids_for_receipt)
        team_for_receipt = []
        for candidate in eligible:
            component_id = candidate["component_id"]
            roles = [
                "lead_orchestrator" if component_id == leader_id
                else "co_orchestrator" if component_id in co_ids
                else "domain_specialist"
            ]
            roles.extend(
                role for role in task.get("desired_roles", [])
                if role in components[component_id]["supported_roles"] and role not in roles
            )
            team_for_receipt.append({**candidate, "assigned_roles": roles})
        return {
            "schema_version": "1.1.0",
            "decision_id": _decision_id(material),
            "decision_status": status,
            "task_id": task["task_id"],
            "task_revision": task["task_revision"],
            "context_revision": task["context_revision"],
            "task_scope_digest": task["scope_digest"],
            "graph_revision": graph["graph_revision"],
            "graph_digest": graph_hash,
            "task_digest": task_hash,
            "handoff_digest": handoff_hash,
            "capability_assurance_digest": assurance_hash,
            "capability_assurance": assurance["profiles"],
            "selection_weights": w,
            "leadership": {
                "lead_coordinator": leader,
                "proposed_next_lead": next_leader,
                "co_leads": co_lead_list,
                "transfer_state": state,
                "transfer_record": transfer,
            },
            "team_members": team_for_receipt,
            "collaboration_relationships": collaboration,
            "team_capability_coverage": round(len(team_caps & set(required_ids)) / len(required_ids), 6),
            "missing_capabilities": missing,
            "candidate_scores": scored,
            "governance": {
                "execution_authorization": "NOT_GRANTED",
                "approval_state": "UNCHANGED",
                "permission_state": "UNCHANGED",
                "governance_policy_ref": task["governance_policy_ref"],
            },
            "explanations": [
                "CAPABILITY_CLAIMED is visible for forensics but never counts toward verified coverage or leadership.",
                "CAPABILITY_EVIDENCE_VERIFIED requires a current signed source attestation bound to canonical repository, version, commit, path, blob and package digest.",
                "CAPABILITY_PERFORMANCE_VALIDATED requires independently signed, current evaluation evidence across distinct runs, evaluators and verifier keys.",
                "Only capabilities at or above the task's minimum assurance state count toward verified team coverage.",
                "A prior leader is accepted only from a strict, signed, ledger-anchored receipt and verified graph/task snapshots.",
                "Leadership transfer commits only after every context reference is reconciled against the existing HSO audit chain.",
                "Task leadership remains a recommendation and never grants execution permission or governance approval.",
            ],
            "receipt_signing_key_id": None,
            "receipt_signature": None,
            "audit_anchor": None,
        }

    result = build_result(transfer_state, active, blocked_next, transfer_candidate, co_leads)
    result = seal_receipt(result, trusted_keys)
    if audit_ledger_path is not None:
        try:
            result["audit_anchor"] = append_decision_receipt(result, audit_ledger_path)
        except (OSError, SomAuditError, ValueError) as exc:
            if transfer_state == "TRANSFER_VERIFIED":
                transfer_state = "TRANSFER_BLOCKED_AUDIT_UNAVAILABLE"
                active = retained_previous
                transfer_candidate = None
                co_leads = []
                result = seal_receipt(
                    build_result(transfer_state, active, blocked_next, transfer_candidate, co_leads),
                    trusted_keys,
                )
            # An unanchored receipt is returned for diagnostics only; it cannot authorize a later handoff.
            result["audit_anchor"] = None

    result["receipt_digest"] = result.get("receipt_digest") or digest({
        key: value for key, value in result.items()
        if key not in {"receipt_digest", "receipt_signature", "receipt_signing_key_id", "audit_anchor"}
    })
    validate(result, "decision_receipt", schema)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("graph")
    parser.add_argument("task")
    parser.add_argument("--previous")
    parser.add_argument("--previous-context")
    parser.add_argument("--handoff")
    parser.add_argument("--audit-ledger")
    parser.add_argument("--output")
    args = parser.parse_args(argv)
    try:
        previous_context = load(args.previous_context) if args.previous_context else None
        result = resolve(
            load(args.graph),
            load(args.task),
            load(args.previous) if args.previous else None,
            load(args.handoff) if args.handoff else None,
            previous_context=previous_context,
            audit_ledger_path=args.audit_ledger,
        )
    except SomError as exc:
        print(f"HSAR-SOM: {exc}", file=sys.stderr)
        return 2
    payload = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    Path(args.output).write_text(payload, encoding="utf-8") if args.output else print(payload, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
