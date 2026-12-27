"""Deterministic, read-only EDAE WP-01 source resolution.

Consumes caller-supplied provider evidence. Performs no I/O, network access,
credential handling, persistence, or orchestration.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import hashlib
import json
import re
from typing import Any, Mapping


_SHA40 = re.compile(r"^[0-9a-f]{40}$")
_ALLOWED_ANCESTRY = {
    "SAME", "FAST_FORWARD", "NON_FAST_FORWARD", "DIVERGED", "UNKNOWN"
}


@dataclass(frozen=True)
class ResolutionRequest:
    provider: str
    repository_id: str
    resolved_repository_id: str | None
    owner_id: str
    resolved_owner_id: str | None
    repository_full_name: str
    authorized_branch: str
    resolved_branch: str | None
    resolved_head_sha: str | None
    accepted_source_sha: str
    authorization_context_ref: str | None
    source_event_id: str
    observed_at: str
    recorded_at: str
    identity_verified: bool
    authorization_valid: bool
    branch_available: bool = True
    owner_transfer_detected: bool = False
    ancestry_relation: str = "UNKNOWN"
    provider_ref_rewrite_event_ref: str | None = None
    previous_observation: Mapping[str, str] | None = None
    resolver_version: str = "0.1.0"


def _parse_timestamp(value: str, field: str) -> datetime:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{field} must be a non-empty ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be a valid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must include a timezone offset")
    return parsed


def _canonical_digest(payload: Mapping[str, Any]) -> str:
    encoded = json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _base_receipt(request: ResolutionRequest) -> dict[str, Any]:
    return {
        "receipt_version": "1.0",
        "resolver_version": request.resolver_version,
        "provider": request.provider,
        "repository_id": request.repository_id,
        "resolved_repository_id": request.resolved_repository_id,
        "owner_id": request.owner_id,
        "resolved_owner_id": request.resolved_owner_id,
        "repository_full_name": request.repository_full_name,
        "authorized_branch": request.authorized_branch,
        "resolved_branch": request.resolved_branch,
        "resolved_head_sha": request.resolved_head_sha,
        "accepted_source_sha": request.accepted_source_sha,
        "authorization_context_ref": request.authorization_context_ref,
        "source_event_id": request.source_event_id,
        "observed_at": request.observed_at,
        "recorded_at": request.recorded_at,
        "identity_verified": request.identity_verified,
        "authorization_valid": request.authorization_valid,
        "owner_transfer_detected": request.owner_transfer_detected,
        "branch_available": request.branch_available,
        "ancestry_relation": request.ancestry_relation,
        "provider_ref_rewrite_event_ref": request.provider_ref_rewrite_event_ref,
    }


def resolve_source(request: ResolutionRequest) -> dict[str, Any]:
    """Return a deterministic evidence receipt; fail closed on uncertainty."""
    if not request.provider or not request.repository_id or not request.owner_id:
        raise ValueError("provider, repository_id, and owner_id are required")
    if not request.repository_full_name or "/" not in request.repository_full_name:
        raise ValueError("repository_full_name must be owner/repository")
    if not request.authorized_branch or not request.source_event_id:
        raise ValueError("authorized_branch and source_event_id are required")
    if not request.resolver_version:
        raise ValueError("resolver_version is required")

    observed = _parse_timestamp(request.observed_at, "observed_at")
    _parse_timestamp(request.recorded_at, "recorded_at")
    receipt = _base_receipt(request)

    def finish(status: str, outcome: str, reason: str) -> dict[str, Any]:
        result = {
            **receipt,
            "resolution_outcome": outcome,
            "assessment_status": status,
            "reason_code": reason,
        }
        result["evidence_digest"] = _canonical_digest(result)
        return result

    if not request.resolved_repository_id:
        return finish("UNREADABLE", "BLOCKED", "RESOLVED_REPOSITORY_ID_MISSING")
    if request.resolved_repository_id != request.repository_id:
        return finish("UNREADABLE", "BLOCKED", "IDENTITY_MISMATCH")
    if not request.resolved_owner_id:
        return finish("UNREADABLE", "BLOCKED", "RESOLVED_OWNER_ID_MISSING")
    if request.owner_transfer_detected or request.resolved_owner_id != request.owner_id:
        return finish(
            "IDENTITY_REVALIDATION_REQUIRED",
            "BLOCKED",
            "OWNER_IDENTITY_REVALIDATION_REQUIRED",
        )
    if not request.identity_verified:
        return finish("UNREADABLE", "BLOCKED", "PROVIDER_IDENTITY_UNVERIFIED")
    if not request.authorization_context_ref or not request.authorization_valid:
        return finish("AUTH_BLOCKED", "BLOCKED", "AUTHORIZATION_NOT_PROVEN")
    if request.resolved_branch != request.authorized_branch:
        return finish("AUTH_BLOCKED", "BLOCKED", "UNAUTHORIZED_BRANCH")
    if not request.branch_available:
        return finish("BRANCH_UNAVAILABLE", "BLOCKED", "AUTHORIZED_BRANCH_UNAVAILABLE")
    if not request.resolved_head_sha or not _SHA40.fullmatch(request.resolved_head_sha):
        return finish("RESOLUTION_DEFERRED", "BLOCKED", "INVALID_OR_MISSING_HEAD_SHA")
    if not request.accepted_source_sha or not _SHA40.fullmatch(request.accepted_source_sha):
        return finish("RESOLUTION_DEFERRED", "BLOCKED", "INVALID_OR_MISSING_ACCEPTED_SHA")

    previous = request.previous_observation
    if previous:
        if previous.get("source_event_id") == request.source_event_id:
            return finish("RESOLUTION_DEFERRED", "BLOCKED", "DUPLICATE_SOURCE_EVENT")
        previous_observed_at = previous.get("observed_at")
        if previous_observed_at:
            previous_time = _parse_timestamp(previous_observed_at, "previous_observed_at")
            if observed <= previous_time:
                return finish("RESOLUTION_DEFERRED", "BLOCKED", "OUT_OF_ORDER_SOURCE_EVENT")

    relation = request.ancestry_relation
    if relation not in _ALLOWED_ANCESTRY:
        return finish("RESOLUTION_DEFERRED", "HISTORY_UNVERIFIABLE", "INVALID_ANCESTRY_EVIDENCE")
    if request.provider_ref_rewrite_event_ref:
        return finish("HISTORY_DIVERGENCE", "REF_REWRITE_SUSPECTED", "PROVIDER_REF_REWRITE_EVENT")
    if relation == "SAME":
        if request.resolved_head_sha != request.accepted_source_sha:
            return finish("HISTORY_DIVERGENCE", "HISTORY_UNVERIFIABLE", "ANCESTRY_SHA_CONTRADICTION")
        return finish("SOURCE_CURRENT", "UNCHANGED", "SOURCE_SHA_UNCHANGED")
    if relation == "FAST_FORWARD":
        if request.resolved_head_sha == request.accepted_source_sha:
            return finish("HISTORY_DIVERGENCE", "HISTORY_UNVERIFIABLE", "ANCESTRY_SHA_CONTRADICTION")
        return finish("SOURCE_CHANGED", "FAST_FORWARD", "SOURCE_ADVANCED")
    if relation in {"NON_FAST_FORWARD", "DIVERGED"}:
        return finish("HISTORY_DIVERGENCE", relation, "SOURCE_HISTORY_NOT_FAST_FORWARD")
    return finish("RESOLUTION_DEFERRED", "HISTORY_UNVERIFIABLE", "ANCESTRY_NOT_PROVEN")
