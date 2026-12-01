#!/usr/bin/env python3
"""HSAR-SOM, planning-only resolver gated by independently verified evidence."""
from __future__ import annotations
import argparse, hashlib, hmac, json, os, sys
from pathlib import Path
from jsonschema import Draft202012Validator
from tools.hsar_som_assurance import assess_graph, canonical, digest, load_trusted_keys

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
        "$schema": schema["$schema"], "$defs": schema["$defs"], "$ref": f"#/$defs/{definition}"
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
    return {"CLAIMED": 0, "SOURCE_VERIFIED": 1, "PERFORMANCE_VALIDATED": 2}.get(state, 0)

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
        state = profile.get("assurance_state", "CLAIMED")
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
    evidence_strength = freshness if covered else 0.0
    domains = set(task.get("required_domains", []))
    domain_fit = len(domains & set(component.get("domain_tags", []))) / len(domains) if domains else .5
    availability = {"available": 1.0, "capacity_limited": .65, "unavailable": 0.0}[component["availability"]]
    breakdown = {
        "capability_fit": round(capability_fit, 6),
        "evidence_strength": round(evidence_strength, 6),
        "reliability": round(performance, 6),
        "domain_fit": round(domain_fit, 6),
        "availability": availability
    }
    total_score = sum(w[k] * v for k, v in breakdown.items())
    return {
        "component_id": component["component_id"], "display_name": component["display_name"],
        "entity_type": component["entity_type"], "score": round(total_score, 6),
        "score_breakdown": breakdown,
        "matched_capabilities": sorted(r["capability_id"] for r in covered),
        "claimed_capability_matches": sorted(claim_matches),
        "capability_coverage": round(covered_weight / total, 6) if total else 1.0,
        "eligible": bool(covered) and component["status"] == "active" and component["availability"] != "unavailable",
        "minimum_assurance_state": minimum_state,
        "performance_validation": {
            "evaluation_profile": task["evaluation_profile"],
            "mean_wilson_lower_bound_95": round(performance, 6) if confidence_values else None,
            "evaluated_capability_count": len(confidence_values)
        }
    }

def handoff_is_complete(previous, task, handoff):
    if not isinstance(handoff, dict) or not isinstance(previous, dict):
        return False
    required = {"previous_decision_id", "task_scope_digest", "context_revision", "transfer_reason",
                "completed_work_refs", "pending_work_refs", "open_risk_refs", "decision_refs", "artifact_refs", "approval_state_refs"}
    if not required.issubset(handoff):
        return False
    list_fields = required - {"previous_decision_id", "task_scope_digest", "context_revision", "transfer_reason"}
    return (
        handoff["previous_decision_id"] == previous.get("decision_id")
        and handoff["task_scope_digest"] == task["scope_digest"]
        and handoff["context_revision"] == task["context_revision"]
        and isinstance(handoff["transfer_reason"], str) and bool(handoff["transfer_reason"].strip())
        and all(isinstance(handoff[k], list) for k in list_fields)
    )

def _receipt_payload(receipt):
    excluded = {"receipt_digest", "receipt_key_id", "receipt_signature", "receipt_trust_state"}
    return {key: value for key, value in receipt.items() if key not in excluded}

def _receipt_signature_material(receipt_digest, decision_id, key_id, trust_state):
    return canonical({
        "decision_id": decision_id,
        "receipt_digest": receipt_digest,
        "key_id": key_id,
        "receipt_trust_state": trust_state
    }).encode("utf-8")

def sign_decision_receipt(result, trusted_keys):
    candidates = {
        key_id: config for key_id, config in trusted_keys.items()
        if isinstance(config, dict) and "decision_receipt" in config.get("allowed_evidence_types", [])
        and isinstance(config.get("secret"), str) and config["secret"]
    }
    requested_key = os.environ.get("HSAR_SOM_DECISION_SIGNING_KEY_ID")
    if requested_key:
        config = candidates.get(requested_key)
        if config is None:
            raise SomError("configured decision signing key is absent or lacks decision_receipt scope")
        key_id = requested_key
    elif len(candidates) == 1:
        key_id, config = next(iter(candidates.items()))
    else:
        key_id, config = None, None

    result["receipt_digest"] = digest(result)
    if config is None:
        result["receipt_key_id"] = None
        result["receipt_signature"] = None
        result["receipt_trust_state"] = "UNSIGNED_NOT_HANDOFF_ELIGIBLE"
        return result

    trust_state = "SIGNED"
    material = _receipt_signature_material(
        result["receipt_digest"], result["decision_id"], key_id, trust_state
    )
    signature = hmac.new(config["secret"].encode("utf-8"), material, hashlib.sha256).hexdigest()
    result["receipt_key_id"] = key_id
    result["receipt_signature"] = signature
    result["receipt_trust_state"] = trust_state
    return result

def previous_receipt_integrity_valid(previous, trusted_keys, schema):
    if not isinstance(previous, dict):
        return False
    try:
        validate(previous, "decision_receipt", schema)
    except SomError:
        return False
    if previous.get("receipt_trust_state") != "SIGNED":
        return False
    key_id = previous.get("receipt_key_id")
    config = trusted_keys.get(key_id) if isinstance(key_id, str) else None
    if (not isinstance(config, dict) or "decision_receipt" not in config.get("allowed_evidence_types", [])
            or not isinstance(config.get("secret"), str) or not config["secret"]):
        return False
    expected_digest = digest(_receipt_payload(previous))
    if not hmac.compare_digest(str(previous.get("receipt_digest", "")), expected_digest):
        return False
    material = _receipt_signature_material(
        expected_digest, previous["decision_id"], key_id, previous["receipt_trust_state"]
    )
    expected_signature = hmac.new(config["secret"].encode("utf-8"), material, hashlib.sha256).hexdigest()
    return hmac.compare_digest(str(previous.get("receipt_signature", "")), expected_signature)

def resolve(graph, task, previous=None, handoff=None, schema=None, trusted_keys=None, now=None):
    schema = schema or load(SCHEMA_PATH)
    trusted_keys = trusted_keys if trusted_keys is not None else load_trusted_keys()
    validate(graph, "capability_graph", schema)
    validate(task, "task_context", schema)
    handoff_schema_valid = True
    if handoff is not None:
        try:
            validate(handoff, "leadership_handoff", schema)
        except SomError:
            handoff_schema_valid = False
    components = {c["component_id"]: c for c in graph["components"]}
    if len(components) != len(graph["components"]):
        raise SomError("duplicate component_id in capability graph")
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
    minimum_state = task.get("selection_policy", {}).get(
        "minimum_assurance_state", "PERFORMANCE_VALIDATED")
    if task["risk_level"] in {"high", "critical"} or task["priority"] == "critical":
        minimum_state = "PERFORMANCE_VALIDATED"
    if minimum_state not in {"SOURCE_VERIFIED", "PERFORMANCE_VALIDATED"}:
        raise SomError("minimum_assurance_state must be SOURCE_VERIFIED or PERFORMANCE_VALIDATED")
    w = weights(task)
    scored = [
        score(c, task, assurance_index, w, minimum_state)
        for c in graph["components"]
        if c["status"] == "active" and c["availability"] != "unavailable"
    ]
    scored.sort(key=lambda item: (-item["score"], item["component_id"]))
    eligible = [
        c for c in scored if c["eligible"]
        and c["score"] >= task.get("selection_policy", {}).get("minimum_lead_score", .25)
    ]
    team_caps = {cap for candidate in eligible for cap in candidate["matched_capabilities"]}
    missing = sorted(set(required_ids) - team_caps)
    participant_ids = {c["component_id"] for c in eligible}
    pairs = {}
    explicit = {"overlaps_with", "complements", "collaborates_with", "co_leads"}
    for edge in graph["edges"]:
        rel, a, b = edge["relation_type"], edge["source_component_id"], edge["target_component_id"]
        if rel in explicit and a in participant_ids and b in participant_ids and a != b:
            a, b = sorted((a, b))
            pairs.setdefault((a, b, rel), set()).update(edge.get("capability_ids", []))
    matched = {c["component_id"]: set(c["matched_capabilities"]) for c in eligible}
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
        "source_component_id": a, "target_component_id": b, "relationship": rel,
        "capability_ids": sorted(caps),
        "trigger": "capability_overlap" if rel == "overlaps_with" else
                   "capability_complementarity" if rel == "complements" else "explicit_relationship"
    } for (a, b, rel), caps in sorted(pairs.items())]
    proposed = eligible[0] if eligible else None
    previous_lead = previous.get("leadership", {}).get("lead_coordinator") if isinstance(previous, dict) else None
    active, blocked_next = proposed, None
    transfer_state, transfer_record = "NOT_REQUIRED", None
    if previous_lead and proposed and previous_lead.get("component_id") != proposed["component_id"]:
        previous_id = previous_lead.get("component_id")
        previous_component = components.get(previous_id)
        if not previous_receipt_integrity_valid(previous, trusted_keys, schema):
            transfer_state, blocked_next, active = "TRANSFER_BLOCKED_PREVIOUS_RECEIPT_UNVERIFIED", proposed, None
        else:
            prior_capabilities = previous_component.get("capabilities", []) if previous_component else []
            prior_proof = any(
                assurance_index.get((previous_id, cap["capability_id"]), {}).get("assurance_state")
                == "PERFORMANCE_VALIDATED"
                for cap in prior_capabilities
            )
            if previous_component is None or not prior_proof:
                transfer_state, blocked_next, active = "TRANSFER_BLOCKED_PREVIOUS_LEAD_UNPROVEN", proposed, None
            elif handoff_schema_valid and handoff_is_complete(previous, task, handoff):
                transfer_state = "TRANSFER_VERIFIED"
                transfer_record = {
                    "from_component_id": previous_id,
                    "to_component_id": proposed["component_id"],
                    "previous_decision_id": previous["decision_id"],
                    "transfer_reason": handoff["transfer_reason"],
                    "task_scope_digest": handoff["task_scope_digest"],
                    "context_revision": handoff["context_revision"],
                    "carried_forward": {k: handoff[k] for k in (
                        "completed_work_refs", "pending_work_refs", "open_risk_refs",
                        "decision_refs", "artifact_refs", "approval_state_refs")}
                }
            else:
                retained = dict(previous_lead)
                retained["retained_pending_handoff"] = True
                active = retained
                transfer_state, blocked_next = "TRANSFER_BLOCKED_CONTEXT_GAP", proposed
    missing_status = "READY_WITH_COVERAGE_GAPS" if missing else "READY"
    decision_status = (
        transfer_state if transfer_state.startswith("TRANSFER_BLOCKED_")
        else missing_status if active else "NO_ELIGIBLE_LEAD"
    )
    margin = task.get("selection_policy", {}).get("co_lead_margin", .025)
    co_leads = [
        c for c in eligible[1:] if proposed and proposed["score"] - c["score"] <= margin
    ] if proposed and decision_status not in {
        "TRANSFER_BLOCKED_CONTEXT_GAP", "TRANSFER_BLOCKED_PREVIOUS_LEAD_UNPROVEN", "TRANSFER_BLOCKED_PREVIOUS_RECEIPT_UNVERIFIED"
    } else []
    lead_id = active["component_id"] if active else None
    co_ids = {c["component_id"] for c in co_leads}
    team = []
    for candidate in eligible:
        cid, roles = candidate["component_id"], []
        roles.append("lead_orchestrator" if cid == lead_id else "co_orchestrator" if cid in co_ids else "domain_specialist")
        roles.extend(r for r in task.get("desired_roles", []) if r in components[cid]["supported_roles"] and r not in roles)
        team.append({**candidate, "assigned_roles": roles})
    graph_hash, task_hash = digest(graph), digest(task)
    handoff_hash = digest(handoff) if handoff is not None else None
    assurance_hash = digest(assurance["profiles"])
    material = {
        "task_id": task["task_id"], "task_digest": task_hash, "graph_digest": graph_hash,
        "assurance_digest": assurance_hash, "lead": lead_id, "co_leads": sorted(co_ids),
        "transfer_state": transfer_state, "handoff_digest": handoff_hash
    }
    result = {
        "schema_version": "1.1.0",
        "decision_id": "HSAR-SOM-" + digest(material)[:16].upper(),
        "decision_status": decision_status, "task_id": task["task_id"],
        "task_revision": task["task_revision"], "task_scope_digest": task["scope_digest"],
        "graph_revision": graph["graph_revision"], "graph_digest": graph_hash,
        "task_digest": task_hash, "handoff_digest": handoff_hash,
        "capability_assurance_digest": assurance_hash,
        "capability_assurance": assurance["profiles"],
        "selection_weights": w,
        "leadership": {
            "lead_coordinator": active, "proposed_next_lead": blocked_next,
            "co_leads": co_leads, "transfer_state": transfer_state, "transfer_record": transfer_record
        },
        "team_members": team, "collaboration_relationships": collaboration,
        "team_capability_coverage": round(len(team_caps & set(required_ids)) / len(required_ids), 6),
        "missing_capabilities": missing, "candidate_scores": scored,
        "governance": {
            "execution_authorization": "NOT_GRANTED", "approval_state": "UNCHANGED",
            "permission_state": "UNCHANGED", "governance_policy_ref": task["governance_policy_ref"]
        },
        "explanations": [
            "CLAIMED capabilities never count toward coverage or leadership eligibility.",
            "SOURCE_VERIFIED requires a current signed source attestation bound to repository, package version, commit, path and blob digest.",
            "PERFORMANCE_VALIDATED requires current signed evaluations across multiple runs and a minimum 95% Wilson lower bound.",
            "Performance is compared only within the task's declared evaluation profile.",
            "Task leadership remains a recommendation and never grants execution permission or governance approval."
        ]
    }
    sign_decision_receipt(result, trusted_keys)
    validate(result, "decision_receipt", schema)
    return result

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("graph"); parser.add_argument("task")
    parser.add_argument("--previous"); parser.add_argument("--handoff"); parser.add_argument("--output")
    args = parser.parse_args(argv)
    try:
        result = resolve(load(args.graph), load(args.task), load(args.previous) if args.previous else None,
                         load(args.handoff) if args.handoff else None)
    except SomError as exc:
        print(f"HSAR-SOM: {exc}", file=sys.stderr); return 2
    payload = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    Path(args.output).write_text(payload, encoding="utf-8") if args.output else print(payload, end="")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
