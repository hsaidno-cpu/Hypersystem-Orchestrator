"""Provider-neutral, fail-closed HSO adapter for the pinned Founder Skill source.

This module is deliberately inactive until an operator supplies a named OCI host,
a digest-pinned runner image, the exact upstream checkout, and a scoped GOV-01
activation decision. It never falls back to host Python execution.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import tempfile
import uuid
from decimal import Decimal, InvalidOperation
from pathlib import Path, PurePosixPath
from typing import Any, Callable, Mapping, Protocol

UPSTREAM_REPOSITORY = "Jakeschincariol/founder-skill"
UPSTREAM_COMMIT = "fd9385b0cfe1b96bebce3898fbd506d73eff5a9d"
ADAPTER_ID = "growthforge-founder-skill-methodology-source"

# GrowthForge remains the sole HSO business-domain owner. Founder Skill methods
# are child extensions, not independent top-level orchestrators.
SKILL_ROUTES: dict[str, dict[str, Any]] = {
    "founder-board": {"primary_owner": "business-strategy", "supporting": ["growthforge-orchestrator"], "boundary": "Advisory decision lenses; no approval authority."},
    "founder-competitors": {"primary_owner": "market-customer-intelligence", "supporting": ["data-decision-intelligence"], "boundary": "Public-source facts require URL, date, geography and provenance."},
    "founder-consumer": {"primary_owner": "market-customer-intelligence", "supporting": ["growth-experimentation-optimization"], "boundary": "Synthetic panel only; never real customer evidence."},
    "founder-pricing": {"primary_owner": "product-offer-innovation", "supporting": ["financial-modeling-unit-economics", "growth-experimentation-optimization"], "boundary": "Price outputs are hypotheses until a real experiment is observed."},
    "founder-offer": {"primary_owner": "product-offer-innovation", "supporting": ["copywriting-conversion", "financial-modeling-unit-economics"], "boundary": "Offers must be feasible, costed and substantiated."},
    "founder-cfo": {"primary_owner": "financial-modeling-unit-economics", "supporting": ["data-decision-intelligence"], "boundary": "Computed projections only; not tax/accounting certification."},
    "founder-marketing": {"primary_owner": "marketing-campaigns", "supporting": ["content-studio", "copywriting-conversion", "brand-positioning"], "boundary": "No fabricated proof, outcomes, reach or conversion."},
    "founder-brand": {"primary_owner": "brand-positioning", "supporting": ["copywriting-conversion"], "boundary": "Creative direction is not trademark clearance."},
    "founder-ops": {"primary_owner": "operations-automation", "supporting": ["customer-lifecycle-crm"], "boundary": "An SOP is not evidence that operations were executed."},
    "founder-launch": {"primary_owner": "marketing-campaigns", "supporting": ["growth-experimentation-optimization", "operations-automation"], "boundary": "A launch plan is not an observed launch or experiment."},
    "founder-plan": {"primary_owner": "business-strategy", "supporting": ["financial-modeling-unit-economics", "business-documents-presentations"], "boundary": "Compilation is not independent evaluation or proof of profitability."},
}

EXECUTORS: dict[str, dict[str, str]] = {
    "unit-economics": {"path": "skills/founder-cfo/unit_economics.py", "kind": "financial"},
    "consumer-panel": {"path": "skills/founder-consumer/panel.py", "kind": "simulation"},
    "van-westendorp": {"path": "skills/founder-pricing/van_westendorp.py", "kind": "pricing"},
    "business-plan-compiler": {"path": "skills/founder-plan/compile.py", "kind": "document"},
}
SUPPORTED_LOCALES = {"id-ID", "en-US"}
_CURRENCY = re.compile(r"^[A-Z]{3}$")
_RUN_ID = re.compile(r"^[a-f0-9-]{36}$")
EXECUTOR_SKILLS: dict[str, str] = {
    "unit-economics": "founder-cfo",
    "consumer-panel": "founder-consumer",
    "van-westendorp": "founder-pricing",
    "business-plan-compiler": "founder-plan",
}
_IMAGE = re.compile(r"^[^\s@]+@sha256:[a-f0-9]{64}$")
_ALLOWED_PLAN_FILES = {
    "idea.md", "summary.md", "board.md", "competitors.md", "panel/results.md",
    "pricing.md", "offer.md", "cfo.md", "marketing.md", "brand.md", "ops.md",
    "launch.md", "numbers.json",
}


class AdapterError(ValueError):
    """Raised when a request violates the adapter contract."""


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def strict_json_loads(value: str) -> Any:
    """Reject JavaScript NaN/Infinity extensions instead of accepting non-JSON numbers."""
    def reject_constant(token: str) -> Any:
        raise AdapterError("non-finite JSON constant is forbidden: " + token)
    try:
        return json.loads(value, parse_constant=reject_constant)
    except json.JSONDecodeError as exc:
        raise AdapterError("invalid JSON output from executor") from exc


def sha256_hex(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def parse_number(value: Any, locale: str) -> Decimal:
    """Parse a finite number with an explicitly declared locale.

    Ambiguous strings are rejected when no locale is supplied. Supported locale
    forms are strict: id-ID uses 1.234,56 and en-US uses 1,234.56.
    """
    if locale not in SUPPORTED_LOCALES:
        raise AdapterError("number_locale must be explicitly set to id-ID or en-US")
    if isinstance(value, bool) or value is None:
        raise AdapterError("numeric value must not be boolean or null")
    if isinstance(value, (int, float, Decimal)):
        try:
            number = Decimal(str(value))
        except InvalidOperation as exc:
            raise AdapterError("invalid numeric value") from exc
    elif isinstance(value, str):
        raw = value.strip().replace(" ", "")
        raw = raw.replace("Rp", "").replace("$", "").replace("€", "")
        if not raw:
            raise AdapterError("numeric string is empty")
        if locale == "id-ID":
            valid = re.fullmatch(r"[+-]?(?:\d+|\d{1,3}(?:\.\d{3})+)(?:,\d+)?", raw)
            if not valid:
                raise AdapterError("invalid id-ID number; expected 1.234,56 or 1234,56")
            raw = raw.replace(".", "").replace(",", ".")
        else:
            valid = re.fullmatch(r"[+-]?(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d+)?", raw)
            if not valid:
                raise AdapterError("invalid en-US number; expected 1,234.56 or 1234.56")
            raw = raw.replace(",", "")
        try:
            number = Decimal(raw)
        except InvalidOperation as exc:
            raise AdapterError("invalid numeric value") from exc
    else:
        raise AdapterError("numeric value must be a number or locale-formatted string")
    if not number.is_finite():
        raise AdapterError("NaN and Infinity are forbidden")
    return number


def _as_float(value: Any, locale: str, field: str, *, minimum: Decimal | None = None, exclusive: bool = False) -> float:
    number = parse_number(value, locale)
    if minimum is not None and (number <= minimum if exclusive else number < minimum):
        relation = ">" if exclusive else ">="
        raise AdapterError("%s must be %s %s" % (field, relation, minimum))
    converted = float(number)
    if not math.isfinite(converted):
        raise AdapterError("%s is outside finite float range" % field)
    return converted


def canonicalize_financial_spec(spec: Mapping[str, Any], locale: str, currency: str) -> dict[str, Any]:
    if locale not in SUPPORTED_LOCALES:
        raise AdapterError("unsupported or missing number_locale")
    if not isinstance(currency, str) or not _CURRENCY.fullmatch(currency):
        raise AdapterError("currency must be an explicit ISO-4217-style three-letter code")
    if not isinstance(spec, Mapping):
        raise AdapterError("numbers must be a JSON object")
    if not isinstance(spec.get("business"), str) or not spec["business"].strip():
        raise AdapterError("business is required")
    if not isinstance(spec.get("unit"), str) or not spec["unit"].strip():
        raise AdapterError("unit is required")

    result = dict(spec)
    for key in ("variable", "fixed_monthly", "startup"):
        if key not in spec or not isinstance(spec[key], list):
            raise AdapterError("%s must be explicitly supplied as an array; use [] only when the cost category is truly empty" % key)
        clean_items = []
        for index, item in enumerate(spec[key]):
            if not isinstance(item, Mapping) or "cost" not in item:
                raise AdapterError("%s[%d] must contain an explicit cost" % (key, index))
            clean = dict(item)
            clean["cost"] = _as_float(item["cost"], locale, "%s[%d].cost" % (key, index), minimum=Decimal("0"))
            clean_items.append(clean)
        result[key] = clean_items

    if "price" not in spec:
        raise AdapterError("price is required")
    result["price"] = _as_float(spec["price"], locale, "price", minimum=Decimal("0"), exclusive=True)
    result["days_per_month"] = _as_float(spec.get("days_per_month", 30), locale, "days_per_month", minimum=Decimal("0"), exclusive=True)
    if result["days_per_month"] > 31:
        raise AdapterError("days_per_month cannot exceed 31")
    if "plan_per_day" in spec:
        result["plan_per_day"] = _as_float(spec["plan_per_day"], locale, "plan_per_day", minimum=Decimal("0"))
    if "ramp_per_day" in spec:
        ramp = spec["ramp_per_day"]
        if not isinstance(ramp, list) or len(ramp) != 12:
            raise AdapterError("ramp_per_day must contain exactly 12 monthly values")
        result["ramp_per_day"] = [_as_float(v, locale, "ramp_per_day[%d]" % i, minimum=Decimal("0")) for i, v in enumerate(ramp)]
    if "plan_per_day" not in result and "ramp_per_day" not in result:
        raise AdapterError("plan_per_day or ramp_per_day is required")
    if result.get("plan_per_day", 0) == 0 and not any(result.get("ramp_per_day", [])):
        raise AdapterError("planned volume must contain at least one positive value")
    if "capacity_per_day" in spec and spec["capacity_per_day"] is not None:
        result["capacity_per_day"] = _as_float(spec["capacity_per_day"], locale, "capacity_per_day", minimum=Decimal("0"), exclusive=True)
    result["currency"] = currency
    result["number_locale"] = locale
    return result


def normalize_price_answers(answers: Any, locale: str) -> list[dict[str, Any]]:
    if not isinstance(answers, list):
        raise AdapterError("answers must be an array")
    normalized = []
    for index, answer in enumerate(answers):
        if not isinstance(answer, Mapping):
            raise AdapterError("answers[%d] must be an object" % index)
        identifier = answer.get("id")
        if not isinstance(identifier, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,32}", identifier):
            raise AdapterError("answers[%d].id is invalid" % index)
        fields = ("too_cheap", "cheap", "expensive", "too_expensive")
        values = [_as_float(answer.get("price_" + key), locale, "answers[%d].price_%s" % (index, key), minimum=Decimal("0"), exclusive=True) for key in fields]
        if not values[0] <= values[1] <= values[2] <= values[3]:
            raise AdapterError("answers[%d] price thresholds must be ordered too_cheap <= cheap <= expensive <= too_expensive" % index)
        buys = answer.get("buys")
        reason_code = answer.get("reason_code", "other")
        reason = answer.get("reason", "")
        if not isinstance(buys, bool):
            raise AdapterError("answers[%d].buys must be an explicit boolean" % index)
        if reason_code not in {"price", "habit", "need", "trust", "quality", "convenience", "timing", "values", "other"}:
            raise AdapterError("answers[%d].reason_code is invalid" % index)
        if not isinstance(reason, str) or len(reason) > 2000:
            raise AdapterError("answers[%d].reason must be text of at most 2000 characters" % index)
        normalized.append({
            "id": identifier,
            "buys": buys,
            "reason_code": reason_code,
            "reason": reason,
            **{"price_" + key: value for key, value in zip(fields, values)},
        })
    if len(normalized) < 5:
        raise AdapterError("Van Westendorp requires at least five complete valid responses")
    if len({row["id"] for row in normalized}) != len(normalized):
        raise AdapterError("answer IDs must be unique within an execution")
    return normalized


def verify_simulated_price_provenance(answers: Any, run_manifest: Mapping[str, Any]) -> dict[str, Any]:
    """Require every price response to belong to the exact synthetic panel run."""
    if not isinstance(answers, list) or len(answers) < 5:
        raise AdapterError("at least five simulated price responses are required")
    required = ("run_id", "persona_ids", "pitch_sha256", "customer_sha256")
    if any(key not in run_manifest for key in required):
        raise AdapterError("price-analysis panel run manifest is incomplete")
    run_id = run_manifest["run_id"]
    persona_ids = run_manifest["persona_ids"]
    if not isinstance(run_id, str) or not _RUN_ID.fullmatch(run_id):
        raise AdapterError("price-analysis run_id must be a UUID")
    if not isinstance(persona_ids, list) or not persona_ids:
        raise AdapterError("price-analysis persona manifest is empty")
    for key in ("pitch_sha256", "customer_sha256"):
        if not isinstance(run_manifest[key], str) or not re.fullmatch(r"[a-f0-9]{64}", run_manifest[key]):
            raise AdapterError("price-analysis %s is invalid" % key)
    seen = set()
    for index, answer in enumerate(answers):
        if not isinstance(answer, Mapping):
            raise AdapterError("price response %d must be an object" % index)
        identifier = answer.get("id")
        if identifier not in persona_ids:
            raise AdapterError("price response references a persona outside the prepared simulation")
        if identifier in seen:
            raise AdapterError("duplicate price response persona ID")
        if answer.get("simulation_run_id") != run_id:
            raise AdapterError("stale or cross-run price response rejected")
        if answer.get("pitch_sha256") != run_manifest["pitch_sha256"] or answer.get("customer_sha256") != run_manifest["customer_sha256"]:
            raise AdapterError("price response pitch/customer hash does not match the prepared simulation")
        seen.add(identifier)
    return {
        "simulation_run_id": run_id,
        "pitch_sha256": run_manifest["pitch_sha256"],
        "customer_sha256": run_manifest["customer_sha256"],
        "sample_count": len(seen),
        "real_customer_count": 0,
        "observed_customer_count": 0,
        "evidence_class": "SIMULATED",
    }


def aggregate_simulated_panel(run_manifest: Mapping[str, Any], responses: Any) -> dict[str, Any]:
    """Aggregate buyer-agent responses only when they bind to the exact prepared run."""
    required_manifest = ("run_id", "persona_ids", "pitch_sha256", "customer_sha256", "dealt")
    if any(key not in run_manifest for key in required_manifest):
        raise AdapterError("panel run manifest is incomplete")
    run_id = run_manifest["run_id"]
    if not isinstance(run_id, str) or not _RUN_ID.fullmatch(run_id):
        raise AdapterError("panel run_id must be a UUID")
    persona_ids = run_manifest["persona_ids"]
    if not isinstance(persona_ids, list) or not persona_ids or len(set(persona_ids)) != len(persona_ids):
        raise AdapterError("panel manifest persona_ids must be a non-empty unique list")
    if run_manifest["dealt"] != len(persona_ids):
        raise AdapterError("panel manifest dealt count does not match persona IDs")
    for digest_key in ("pitch_sha256", "customer_sha256"):
        if not isinstance(run_manifest[digest_key], str) or not re.fullmatch(r"[a-f0-9]{64}", run_manifest[digest_key]):
            raise AdapterError("panel manifest %s is invalid" % digest_key)
    if not isinstance(responses, list):
        raise AdapterError("panel responses must be an array")
    seen = set()
    valid = []
    reason_codes = {"price", "habit", "need", "trust", "quality", "convenience", "timing", "values", "other"}
    for index, response in enumerate(responses):
        if not isinstance(response, Mapping):
            raise AdapterError("panel response %d must be an object" % index)
        identifier = response.get("id")
        if identifier not in persona_ids:
            raise AdapterError("panel response %d references an unknown persona" % index)
        if identifier in seen:
            raise AdapterError("duplicate panel response for %s" % identifier)
        if response.get("simulation_run_id") != run_id:
            raise AdapterError("stale or cross-run panel response rejected for %s" % identifier)
        if response.get("pitch_sha256") != run_manifest["pitch_sha256"] or response.get("customer_sha256") != run_manifest["customer_sha256"]:
            raise AdapterError("panel response provenance does not match the current pitch/customer input")
        if not isinstance(response.get("buys"), bool):
            raise AdapterError("panel response buys field must be boolean")
        if response.get("reason_code") not in reason_codes:
            raise AdapterError("panel response reason_code is invalid")
        reason = response.get("reason", "")
        if not isinstance(reason, str) or len(reason) > 2000:
            raise AdapterError("panel response reason must be text of at most 2000 characters")
        seen.add(identifier)
        valid.append({"id": identifier, "buys": response["buys"], "reason_code": response["reason_code"], "reason": reason})
    buys = sum(1 for row in valid if row["buys"])
    answered = len(valid)
    return {
        "evidence_class": "SIMULATED",
        "not_customer_evidence": True,
        "not_a_forecast": True,
        "real_customer_count": 0,
        "observed_customer_count": 0,
        "simulation_run_id": run_id,
        "pitch_sha256": run_manifest["pitch_sha256"],
        "customer_sha256": run_manifest["customer_sha256"],
        "dealt": len(persona_ids),
        "answered": answered,
        "buys": buys,
        "passes": answered - buys,
        "buy_rate": (buys / answered) if answered else None,
        "complete": answered == len(persona_ids),
        "missing_persona_ids": sorted(set(persona_ids) - seen),
    }


def create_run_id() -> str:
    return str(uuid.uuid4())


def route_skill(skill_id: str) -> dict[str, Any]:
    if skill_id not in SKILL_ROUTES:
        raise AdapterError("unknown Founder Skill identity: %s" % skill_id)
    return {
        "skill_id": skill_id,
        "growthforge_owner": "growthforge-business-os",
        **SKILL_ROUTES[skill_id],
        "execution_mode": "INSTRUCTION_ROUTING_ONLY",
        "runtime_callable": False,
    }


def resolve_executor(skill_id: str) -> str | None:
    """Return an allowlisted executor only for the four implemented skill methods."""
    route_skill(skill_id)
    return next((executor for executor, owner in EXECUTOR_SKILLS.items() if owner == skill_id), None)


def simulated_evidence(panel_result: Mapping[str, Any], run_id: str, input_digest: str) -> dict[str, Any]:
    result = dict(panel_result)
    result.update({
        "evidence_class": "SIMULATED",
        "observed_customer_count": 0,
        "real_customer_count": 0,
        "simulation_run_id": run_id,
        "input_sha256": input_digest,
        "not_customer_evidence": True,
        "not_a_forecast": True,
    })
    return result


def derive_readiness(cfo_result: Mapping[str, Any] | None, panel_result: Mapping[str, Any] | None,
                     min_buy_rate: float = 0.25) -> dict[str, Any]:
    """Derive projections without trusting the upstream compiler's verdict."""
    threshold = parse_number(min_buy_rate, "en-US")
    if threshold < 0 or threshold > 1:
        raise AdapterError("min_buy_rate must be between 0 and 1")
    if cfo_result is None or panel_result is None:
        return {
            "projection_status": "INCOMPLETE_INPUTS",
            "real_market_status": "REAL_MARKET_VALIDATION_PENDING",
            "evidence_class": "COMPUTED",
            "failed_checks": ["CFO and complete panel results are both required"],
            "readiness_verdict": None,
        }
    required_cfo = ("contribution", "year1_profit", "breakeven_per_day")
    if any(key not in cfo_result for key in required_cfo):
        raise AdapterError("CFO output is missing required projection fields")
    try:
        contribution = float(cfo_result["contribution"])
        year1_profit = float(cfo_result["year1_profit"])
        breakeven = math.inf if cfo_result["breakeven_per_day"] is None else float(cfo_result["breakeven_per_day"])
        capacity = None if cfo_result.get("capacity_per_day") is None else float(cfo_result["capacity_per_day"])
    except (TypeError, ValueError, OverflowError) as exc:
        raise AdapterError("CFO projection fields must be numeric") from exc
    if not math.isfinite(contribution) or not math.isfinite(year1_profit) or math.isnan(breakeven):
        raise AdapterError("CFO projection fields must be finite, except an explicit null break-even representing infinity")
    if capacity is not None and (not math.isfinite(capacity) or capacity <= 0):
        raise AdapterError("capacity_per_day must be finite and positive")
    if panel_result.get("evidence_class") != "SIMULATED" or panel_result.get("not_customer_evidence") is not True:
        raise AdapterError("panel evidence must be explicitly tagged SIMULATED")
    if panel_result.get("complete") is not True or panel_result.get("answered") != panel_result.get("dealt"):
        return {
            "projection_status": "INCOMPLETE_INPUTS",
            "real_market_status": "REAL_MARKET_VALIDATION_PENDING",
            "evidence_class": "COMPUTED",
            "failed_checks": ["the simulated panel has unanswered or unverified persona responses"],
            "readiness_verdict": None,
        }
    buy_rate = parse_number(panel_result.get("buy_rate"), "en-US")
    if buy_rate < 0 or buy_rate > 1:
        raise AdapterError("panel buy_rate must be between 0 and 1")
    failed = []
    if contribution <= 0:
        failed.append("unit contribution is not positive")
    if year1_profit <= 0:
        failed.append("year-one operating projection is not positive")
    if not math.isfinite(breakeven):
        failed.append("break-even is undefined or infinite")
    if capacity is not None and breakeven > capacity:
        failed.append("break-even exceeds declared capacity")
    if buy_rate < threshold:
        failed.append("simulated panel buy-rate is below the declared threshold")
    return {
        "projection_status": "PROJECTED_ECONOMICS_FAIL" if failed else "PROJECTED_ECONOMICS_PASS",
        "real_market_status": "REAL_MARKET_VALIDATION_PENDING",
        "evidence_class": "COMPUTED",
        "demand_signal_class": "SIMULATED",
        "failed_checks": failed,
        "readiness_verdict": None,
        "statement": "No business profitability, customer demand or operational outcome is established by this projection.",
    }

def execution_scope_digest(executor_id: str, payload: Mapping[str, Any],
                           runner_image: str, execution_host_id: str) -> str:
    """Digest exact executor, input, source, OCI image and named host scope."""
    if executor_id not in EXECUTORS:
        raise AdapterError("executor is not allowlisted")
    if not _IMAGE.fullmatch(runner_image or ""):
        raise AdapterError("scope digest requires a digest-pinned OCI image")
    if not isinstance(execution_host_id, str) or not execution_host_id.strip():
        raise AdapterError("scope digest requires a named execution host")
    skill_id = payload.get("skill_id")
    if skill_id != EXECUTOR_SKILLS[executor_id]:
        raise AdapterError("executor does not match the requested Founder Skill capability")
    return sha256_hex(canonical_json({
        "skill_id": skill_id,
        "executor_id": executor_id,
        "source_commit_sha": UPSTREAM_COMMIT,
        "input_sha256": sha256_hex(canonical_json(payload)),
        "runner_image": runner_image,
        "execution_host_id": execution_host_id,
    }))

def validate_scoped_approval(executor_id: str, payload: Mapping[str, Any],
                             approval_receipt: Mapping[str, Any] | None,
                             approval_verifier: Callable[[Mapping[str, Any]], bool] | None,
                             runner_image: str, execution_host_id: str) -> str:
    """Require HACP's verifier and a narrow GOV-01 receipt before any OCI call."""
    if not isinstance(approval_receipt, Mapping) or not callable(approval_verifier):
        raise AdapterError("HACP scope-bound GOV-01 approval verifier is required; runtime execution is blocked")
    required = {
        "action_id", "target_repository", "target_path", "target_executor", "skill_id",
        "source_commit_sha", "hso_branch", "hso_head_sha", "hso_base_sha",
        "scope_digest", "ci_evidence", "expires_at", "nonce", "approved_by",
        "runner_image", "execution_host_id",
    }
    missing = sorted(required - set(approval_receipt))
    if missing:
        raise AdapterError("approval receipt is missing: " + ", ".join(missing))
    expected_path = "plugins/founder-skill/" + EXECUTORS[executor_id]["path"]
    if approval_receipt["target_repository"] != "hsaidno-cpu/Hypersystem-Orchestrator":
        raise AdapterError("approval target repository does not match HSO")
    if approval_receipt["target_path"] != expected_path or approval_receipt["target_executor"] != executor_id:
        raise AdapterError("approval target path/executor does not match this invocation")
    skill_id = payload.get("skill_id")
    if skill_id != EXECUTOR_SKILLS[executor_id] or approval_receipt["skill_id"] != skill_id:
        raise AdapterError("approval skill_id does not match the executor-to-skill ownership map")
    if approval_receipt["source_commit_sha"] != UPSTREAM_COMMIT:
        raise AdapterError("approval is bound to a different upstream source commit")
    if approval_receipt["approved_by"] != "GOV-01":
        raise AdapterError("approval must be issued by GOV-01")
    if approval_receipt["runner_image"] != runner_image or not _IMAGE.fullmatch(runner_image or ""):
        raise AdapterError("approval runner image digest does not match the configured OCI image")
    if approval_receipt["execution_host_id"] != execution_host_id or not execution_host_id:
        raise AdapterError("approval execution host does not match the named provider host")
    for field in ("hso_head_sha", "hso_base_sha"):
        if not isinstance(approval_receipt[field], str) or not re.fullmatch(r"[a-f0-9]{40}", approval_receipt[field]):
            raise AdapterError("approval %s must be an exact 40-character commit SHA" % field)
    if not isinstance(approval_receipt["hso_branch"], str) or not approval_receipt["hso_branch"].strip():
        raise AdapterError("approval must bind an exact HSO feature branch")
    if not isinstance(approval_receipt["nonce"], str) or len(approval_receipt["nonce"]) < 16:
        raise AdapterError("approval nonce is missing or too short")
    evidence = approval_receipt["ci_evidence"]
    if not isinstance(evidence, Mapping) or evidence.get("conclusion") != "success" or evidence.get("head_sha") != approval_receipt["hso_head_sha"]:
        raise AdapterError("approval must bind successful CI evidence to the exact approved HSO head")
    expected_scope = execution_scope_digest(executor_id, payload, runner_image, execution_host_id)
    if approval_receipt["scope_digest"] != expected_scope:
        raise AdapterError("approval scope digest does not match this exact input, executor, image and host")
    try:
        verified = approval_verifier(approval_receipt)
    except Exception as exc:
        raise AdapterError("HACP approval verification failed closed") from exc
    if verified is not True:
        raise AdapterError("HACP approval verifier did not accept the scoped GOV-01 receipt")
    action_id = approval_receipt["action_id"]
    if not isinstance(action_id, str) or not action_id.strip():
        raise AdapterError("approval action_id is invalid")
    if payload.get("action_id") != action_id:
        raise AdapterError("payload Action ID does not match the approval receipt")
    return action_id

def mask_upstream_compiler_verdict(report_text: str) -> str:
    """Do not present the upstream compiler's incomplete-input verdict as HSO acceptance."""
    return re.sub(
        r"(?m)^\*\*Verdict: .*?\*\*$",
        "**HSO status: UPSTREAM VERDICT UNTRUSTED; review the evidence gates below.**",
        report_text,
        count=1,
    )


class SandboxProvider(Protocol):
    """Provider-neutral execution contract; provider choices stay behind this boundary."""

    @property
    def configured(self) -> bool: ...

    def execute(self, executor_id: str, payload: Mapping[str, Any], source_root: Path, approval_receipt: Mapping[str, Any] | None = None) -> dict[str, Any]: ...


class OciSandboxProvider:
    """Run only the four allowlisted upstream Python tools in a locked OCI sandbox."""

    def __init__(self, image: str | None = None, engine: str | None = None,
                 host_id: str | None = None, timeout_seconds: int = 90,
                 max_output_bytes: int = 1_000_000, max_input_bytes: int = 5_000_000,
                 approval_verifier: Callable[[Mapping[str, Any]], bool] | None = None):
        if image is not None and not _IMAGE.fullmatch(image):
            raise AdapterError("runner image must be pinned as image@sha256:<64 lowercase hex>")
        if host_id is not None and not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}", host_id):
            raise AdapterError("host_id must be a stable, non-secret host identifier")
        if approval_verifier is not None and not callable(approval_verifier):
            raise AdapterError("approval_verifier must be a trusted callable")
        if timeout_seconds < 1 or timeout_seconds > 600:
            raise AdapterError("timeout_seconds must be in [1, 600]")
        if max_output_bytes < 1024 or max_output_bytes > 10_000_000:
            raise AdapterError("max_output_bytes must be in [1024, 10000000]")
        if max_input_bytes < 1024 or max_input_bytes > 20_000_000:
            raise AdapterError("max_input_bytes must be in [1024, 20000000]")
        self.image = image
        self.engine = engine or shutil.which("podman") or shutil.which("docker")
        self.host_id = host_id
        self.timeout_seconds = timeout_seconds
        self.max_output_bytes = max_output_bytes
        self.max_input_bytes = max_input_bytes
        self.approval_verifier = approval_verifier

    @property
    def configured(self) -> bool:
        return bool(self.image and self.engine and Path(self.engine).is_file() and os.access(self.engine, os.X_OK) and self.host_id and self.host_id.strip())

    def _run_container(self, executor_id: str, source_root: Path, input_dir: Path,
                       output_dir: Path, args: list[str]) -> subprocess.CompletedProcess[str]:
        if executor_id not in EXECUTORS:
            raise AdapterError("executor is not allowlisted")
        if not self.configured:
            raise AdapterError("OCI sandbox is not configured; host execution fallback is forbidden")
        source = source_root.resolve(strict=True)
        expected = subprocess.run(["git", "-C", str(source), "rev-parse", "HEAD"],
                                  text=True, capture_output=True, timeout=10, check=False)
        if expected.returncode != 0 or expected.stdout.strip() != UPSTREAM_COMMIT:
            raise AdapterError("source checkout does not match the exact approved Founder Skill commit")
        dirty = subprocess.run(["git", "-C", str(source), "status", "--porcelain", "--untracked-files=all"],
                                text=True, capture_output=True, timeout=10, check=False)
        if dirty.returncode != 0 or dirty.stdout.strip():
            raise AdapterError("source checkout must be clean; modified or untracked files are forbidden")
        for folder in (input_dir, output_dir):
            folder.mkdir(parents=True, exist_ok=True)
            os.chmod(folder, 0o755 if folder == input_dir else 0o777)
        script = "/opt/founder-skill/" + EXECUTORS[executor_id]["path"]
        command = [
            self.engine, "run", "--rm",
            "--network=none", "--read-only", "--cap-drop=ALL",
            "--security-opt=no-new-privileges", "--pids-limit=128",
            "--memory=512m", "--cpus=1", "--user=65532:65532",
            "--tmpfs", "/tmp:rw,noexec,nosuid,size=64m",
            "-v", str(source) + ":/opt/founder-skill:ro",
            "-v", str(input_dir.resolve()) + ":/input:ro",
            "-v", str(output_dir.resolve()) + ":/output:rw",
            "--workdir=/opt/founder-skill", self.image,
            "python3", script, *args,
        ]
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": "/tmp"}
        try:
            completed = subprocess.run(command, text=True, capture_output=True,
                                       timeout=self.timeout_seconds, check=False, env=env)
        except subprocess.TimeoutExpired as exc:
            raise AdapterError("executor exceeded the sandbox wall-clock limit") from exc
        if len(completed.stdout.encode("utf-8")) + len(completed.stderr.encode("utf-8")) > self.max_output_bytes:
            raise AdapterError("executor output exceeded the configured output limit")
        if completed.returncode != 0:
            raise AdapterError("sandbox executor failed (%d): %s" % (completed.returncode, completed.stderr[-4000:]))
        return completed

    def execute(self, executor_id: str, payload: Mapping[str, Any], source_root: Path, approval_receipt: Mapping[str, Any] | None = None) -> dict[str, Any]:
        if executor_id not in EXECUTORS:
            raise AdapterError("executor is not allowlisted")
        action_id = validate_scoped_approval(executor_id, payload, approval_receipt, self.approval_verifier, self.image or "", self.host_id or "")
        run_id = create_run_id()
        with tempfile.TemporaryDirectory(prefix="hso-fsk-" + run_id[:8] + "-") as temp:
            root = Path(temp)
            input_dir, output_dir = root / "input", root / "output"
            input_dir.mkdir()
            output_dir.mkdir()
            locale = payload.get("number_locale")
            payload_bytes = canonical_json(payload)
            if len(payload_bytes) > self.max_input_bytes:
                raise AdapterError("invocation payload exceeds the configured input limit")
            input_digest = sha256_hex(payload_bytes)
            if executor_id == "unit-economics":
                spec = canonicalize_financial_spec(payload.get("numbers", {}), locale, payload.get("currency"))
                (input_dir / "numbers.json").write_text(json.dumps(spec, allow_nan=False), encoding="utf-8")
                completed = self._run_container(executor_id, source_root, input_dir, output_dir,
                                                ["/input/numbers.json", "--json"])
                result = strict_json_loads(completed.stdout)
                result["evidence_class"] = "COMPUTED"
                result["currency"] = spec["currency"]
            elif executor_id == "consumer-panel":
                customer = payload.get("customer")
                pitch = payload.get("pitch")
                if not isinstance(customer, Mapping) or not isinstance(pitch, str) or not pitch.strip():
                    raise AdapterError("consumer-panel requires customer object and non-empty pitch")
                n_value = payload.get("n", 100)
                seed_value = payload.get("seed", 7)
                if type(n_value) is not int or type(seed_value) is not int:
                    raise AdapterError("panel size and seed must be integers")
                n = n_value
                seed = seed_value
                if not 1 <= n <= 500:
                    raise AdapterError("panel size must be in [1, 500]")
                (input_dir / "customer.json").write_text(json.dumps(customer, allow_nan=False), encoding="utf-8")
                (input_dir / "pitch.md").write_text(pitch, encoding="utf-8")
                panel_dir = "/output/panel-" + run_id
                self._run_container(executor_id, source_root, input_dir, output_dir,
                    ["--dir", panel_dir, "init", "--customer", "/input/customer.json",
                     "--pitch", "/input/pitch.md", "--n", str(n), "--seed", str(seed)])
                completed = self._run_container(executor_id, source_root, input_dir, output_dir,
                    ["--dir", panel_dir, "prompts", "--wave", str(n)])
                panel_root = output_dir / ("panel-" + run_id)
                state = strict_json_loads((panel_root / "panel.json").read_text(encoding="utf-8"))
                personas = strict_json_loads((panel_root / "personas.json").read_text(encoding="utf-8"))
                briefs_dir = panel_root / "briefs"
                briefs = [{"id": card["id"], "prompt": (briefs_dir / (card["id"] + ".md")).read_text(encoding="utf-8")}
                          for card in personas]
                customer_digest = sha256_hex(canonical_json(customer))
                pitch_digest = sha256_hex(pitch.encode("utf-8"))
                run_manifest = {
                    "run_id": run_id,
                    "persona_ids": [card["id"] for card in personas],
                    "pitch_sha256": pitch_digest,
                    "customer_sha256": customer_digest,
                    "dealt": len(personas),
                    "input_sha256": input_digest,
                }
                result = simulated_evidence({
                    "dealt": len(personas), "seed": state["seed"],
                    "persona_count": len(personas), "answers_count": 0,
                    "run_manifest": run_manifest,
                    "persona_cards": personas,
                    "briefs": briefs,
                    "answers_received": False,
                    "executor_stdout": completed.stdout.strip(),
                }, run_id, input_digest)
                if len(canonical_json(result)) > self.max_output_bytes:
                    raise AdapterError("prepared panel output exceeds the configured result limit")
            elif executor_id == "van-westendorp":
                run_provenance = verify_simulated_price_provenance(payload.get("answers"), payload.get("run_manifest", {}))
                answers = normalize_price_answers(payload.get("answers"), locale)
                folder = input_dir / "answers"
                folder.mkdir()
                for answer in answers:
                    (folder / (answer["id"] + ".json")).write_text(json.dumps(answer, allow_nan=False), encoding="utf-8")
                completed = self._run_container(executor_id, source_root, input_dir, output_dir,
                                                ["/input/answers", "--json"])
                result = json.loads(completed.stdout)
                if payload.get("evidence_class", "SIMULATED") != "SIMULATED":
                    raise AdapterError("v1 pricing executor accepts SIMULATED data only; observed customer evidence must enter through an independently verified HSMART evidence channel")
                result.update(run_provenance)
            else:
                files = payload.get("files")
                if not isinstance(files, Mapping):
                    raise AdapterError("business-plan-compiler requires a files object")
                project = input_dir / "project"
                project.mkdir()
                for name, contents in files.items():
                    if name not in _ALLOWED_PLAN_FILES or not isinstance(contents, str):
                        raise AdapterError("compiler input contains an unsupported file or non-text content")
                    if len(contents.encode("utf-8")) > 1_000_000:
                        raise AdapterError("compiler input file exceeds the 1 MB per-file limit")
                    target = project / PurePosixPath(name)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text(contents, encoding="utf-8")
                numbers_path = project / "numbers.json"
                if not numbers_path.exists():
                    raise AdapterError("compiler requires numbers.json")
                try:
                    financial = strict_json_loads(numbers_path.read_text(encoding="utf-8"))
                except json.JSONDecodeError as exc:
                    raise AdapterError("compiler numbers.json is not valid JSON") from exc
                financial = canonicalize_financial_spec(financial, locale, payload.get("currency"))
                numbers_path.write_text(json.dumps(financial, allow_nan=False), encoding="utf-8")
                completed = self._run_container(executor_id, source_root, input_dir, output_dir,
                    ["--dir", "/input/project", "--out", "/output/business-plan.md"])
                report_path = output_dir / "business-plan.md"
                report_text = report_path.read_text(encoding="utf-8")
                # The upstream compiler's verdict can be positive when required inputs
                # are missing. Never propagate that verdict as HSO readiness.
                report_text = mask_upstream_compiler_verdict(report_text)
                result = {
                    "report_markdown": report_text,
                    "upstream_verdict_trust": "UNTRUSTED_PROJECTION_ONLY",
                    "readiness_verdict": None,
                }
            receipt = {
                "receipt_version": "HSO-FSK-EXECUTION-RECEIPT/1.0.0",
                "adapter_id": ADAPTER_ID,
                "action_id": action_id,
                "execution_host_id": self.host_id,
                "runner_image": self.image,
                "approval": {
                    "approved_by": approval_receipt["approved_by"],
                    "hso_branch": approval_receipt["hso_branch"],
                    "hso_head_sha": approval_receipt["hso_head_sha"],
                    "hso_base_sha": approval_receipt["hso_base_sha"],
                    "ci_run_id": approval_receipt["ci_evidence"]["run_id"],
                    "scope_digest": approval_receipt["scope_digest"],
                    "expires_at": approval_receipt["expires_at"],
                    "nonce_sha256": sha256_hex(approval_receipt["nonce"].encode("utf-8")),
                },
                "run_id": run_id,
                "executor_id": executor_id,
                "source": {"repository": UPSTREAM_REPOSITORY, "commit_sha": UPSTREAM_COMMIT},
                "input_sha256": input_digest,
                "result_sha256": sha256_hex(canonical_json(result)),
                "evidence_class": result.get("evidence_class", "COMPUTED"),
                "sandbox": {
                    "provider": "OCI",
                    "network": "NONE",
                    "source_mount": "READ_ONLY",
                    "input_mount": "READ_ONLY",
                    "output_mount": "WRITABLE_EPHEMERAL",
                    "capabilities": "DROPPED_ALL",
                    "no_new_privileges": True,
                    "host_fallback": False,
                },
                "independent_verification": "NOT_RUN",
                "host_native_acceptance": "NOT_RUN",
            }
            return {"result": result, "receipt": receipt}


def build_invocation_receipt(executor_id: str, input_payload: Mapping[str, Any],
                             result: Mapping[str, Any], provider_state: str) -> dict[str, Any]:
    if executor_id not in EXECUTORS:
        raise AdapterError("executor is not allowlisted")
    if provider_state != "OCI_SANDBOX_EXECUTED":
        raise AdapterError("a receipt cannot claim execution without a completed OCI sandbox run")
    if not isinstance(input_payload.get("action_id"), str) or not input_payload["action_id"].strip():
        raise AdapterError("invocation receipt requires the approved Action ID")
    if input_payload.get("skill_id") != EXECUTOR_SKILLS[executor_id]:
        raise AdapterError("invocation receipt capability does not match its executor")
    return {
        "receipt_version": "HSO-FSK-INVOCATION-RECEIPT/1.0.0",
        "action_id": input_payload["action_id"],
        "skill_id": input_payload["skill_id"],
        "executor_id": executor_id,
        "source_commit": UPSTREAM_COMMIT,
        "input_sha256": sha256_hex(canonical_json(input_payload)),
        "result_sha256": sha256_hex(canonical_json(result)),
        "evidence_class": result.get("evidence_class", "COMPUTED"),
        "provider_state": provider_state,
        "independent_verification": "NOT_RUN",
    }
