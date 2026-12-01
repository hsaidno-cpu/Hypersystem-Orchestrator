#!/usr/bin/env python3
"""Fail-closed authenticated HSO adapter for the Fullstack & AI Orchestrator MCP host."""
from __future__ import annotations

import hashlib
import hmac
import ipaddress
import json
import os
import secrets
import socket
import sqlite3
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

PLUGIN_ID = "plugins_6b0d6890c7648191a6e5c6dd3ea03c3c"
PLUGIN_KEY = "multifunctional-fullstack-developer-orchestrator"
PLUGIN_VERSION = "0.1.0"
RELEASE_ID = "pluginrel_6b0d6893f67081919ef28ba9773b62b9"
SOURCE_REPOSITORY = "hsaidno-cpu/multifunctional-fullstack-developer-orchestrator"
SOURCE_COMMIT = "28aae5b621bb7aa70965e5aff5f9efb1817ebeb0"
SOURCE_SCOPE_DIGEST = "5bbdebfe136cdada85fb709250ba651cc07d59f28adff02d6f24fbbf06cc4cce"
ACTION_ID = "plugin.skill.invoke.fullstack-it-ai-engineering"
HOST_ID = "fullstack-engineering-mcp-host"
SERVER_LABEL = "fullstack_engineering_internal"
TOOL_NAME = "invoke_fullstack_engineering_skill"
OAUTH_SCOPE = "fullstack:invoke"
MCP_PROTOCOL_VERSION = "2025-03-26"
MAX_HTTP_BYTES = 2_000_000
MAX_OUTPUT_CHARS = 60_000
MAX_ARTIFACT_BYTES = 100_000
HTTP_TIMEOUT_SECONDS = 25
ALLOWED_TARGET_SCOPES = {"SYNTHETIC_NON_PRODUCTION_READ_ONLY"}

SKILL_HASHES = {
    "ai-ml-engineering": "2295ac649820fba542a1c4579eced60cef5763cade3f3242e996646c77ac9e1b",
    "application-security-engineering": "9fb4beb2393184579ca608335d3b3d88d075f60a222f47d62722b155abf3d070",
    "backend-api-engineering": "fa0e8d4bd4921d6efd5fde86212a0fc632d5385360263f56d27bfa92dd2a83a7",
    "cloud-devops-platform-engineering": "99b2b4b4923aca2fc08cf9cac928430bd112dbc528e3bf986604146ea21cd84a",
    "data-mlops-evaluation-engineering": "3a228523d36e73caf81a45cdeeb1412b0f8ea0b5bfe96755c0ed13a9146e179f",
    "database-data-engineering": "91171ab02a6b94cded6a2fe16fbcdf1184024267ceef2c7355dd61c7a0d59ba9",
    "developer-experience-tooling": "3f00b95dfe4fe2c6dbaa63b6b86173a0cf211b575f70348b4e0aefbcc34c076b",
    "frontend-engineering": "19ed9ebe45f5f7c8f5b35c34a74eda680747c1546f212ef42376e866bc2ff5d0",
    "integration-distributed-systems": "ea4a9b139b5ede1ba050ac3fb4961b8bba794c8971990cc6e02b75388258182a",
    "it-systems-network-engineering": "b8f3fac8629d7014e0cbed9d45642432d30e3ebd3fd43b6fd90cab6a2297ae11",
    "llm-generative-ai-engineering": "c6c822cc4927579969f9e5375c4f90d2888cb2eda47224db2907a72394489a10",
    "multifunctional-fullstack-developer-orchestrator": "4d660b17bea4d2d405641a290420615caf04e211d68d14ad1d2f9aaa59f83970",
    "quality-test-automation-engineering": "51ba7a16f6febdd17624e89c34c0feb982633002da2992f2bf71cff8601ea95f",
    "release-change-incident-engineering": "2e2e6f47a21c6cfc95e3b4b68c786752499f43c46b8d8fff66f3e179f2bdd55f6",
    "requirements-product-engineering": "d3966f137c6f90de193e5d057f41ed0e4b641b47d14065245b4dd70503867a84",
    "software-modernization-code-quality": "e708a534697a5da488eac97a8f9c5864646d84b327400266ee95c6f2df9f6a43",
    "sre-reliability-performance": "8c2ceff5ef9301208ed3cea5752aa7c760b0f5b8f9619e1802ae7a9c29e5c948",
    "system-architecture-design": "7e77974a057b70aed462a82f81e888f185db3cabc7eb76e03a17112485ee9f73",
    "technical-documentation-governance": "28408bb41db39eebc07eb253199ccfd2ef4280dd2b6ddef146dbd419d51fbe3f",
}


class FullstackMCPError(RuntimeError):
    """Transport, identity, authorization, source-pin, or receipt failure."""


class FullstackOutcomeUnknown(FullstackMCPError):
    """The remote request may have been dispatched; never retry automatically."""


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_json(value: Any) -> str:
    return sha256_bytes(canonical_json(value).encode("utf-8"))


def _required_env(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise FullstackMCPError(f"required HSO Fullstack setting is missing: {name}")
    return value


def _public_https_url(value: str, *, expected_path: str | None = None) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > 2048:
        raise FullstackMCPError("endpoint is missing or invalid")
    parsed = urlsplit(value.strip())
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise FullstackMCPError("host endpoints must use HTTPS without embedded credentials")
    if parsed.query or parsed.fragment or parsed.port not in (None, 443):
        raise FullstackMCPError("endpoint query, fragment, or non-standard port is not permitted")
    host = parsed.hostname.rstrip(".").lower()
    if host in {"localhost", "localhost.localdomain"} or host.endswith((".localhost", ".local", ".internal")):
        raise FullstackMCPError("local/internal endpoints are not permitted")
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        address = None
    if address is not None and not address.is_global:
        raise FullstackMCPError("non-public IP endpoints are not permitted")
    if expected_path is not None and parsed.path.rstrip("/") != expected_path:
        raise FullstackMCPError(f"MCP endpoint path must be {expected_path}")
    if not parsed.path:
        raise FullstackMCPError("endpoint path is required")
    return value.strip().rstrip("/") if expected_path else value.strip()


def _check_public_dns(host: str) -> None:
    try:
        records = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
    except OSError as exc:
        raise FullstackMCPError("endpoint DNS resolution failed") from exc
    addresses = {record[4][0] for record in records}
    if not addresses:
        raise FullstackMCPError("endpoint DNS returned no addresses")
    for raw in addresses:
        try:
            address = ipaddress.ip_address(raw)
        except ValueError as exc:
            raise FullstackMCPError("endpoint DNS returned an invalid address") from exc
        if not address.is_global:
            raise FullstackMCPError("endpoint resolves to a non-public IP address")


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _decode_json_or_sse(raw: bytes) -> dict[str, Any]:
    if not raw.strip():
        return {}
    try:
        value = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        messages = []
        for line in raw.decode("utf-8", errors="replace").splitlines():
            if line.startswith("data:"):
                data = line[5:].strip()
                if data and data != "[DONE]":
                    try:
                        item = json.loads(data)
                    except json.JSONDecodeError:
                        continue
                    if isinstance(item, dict):
                        messages.append(item)
        if not messages:
            raise FullstackMCPError("MCP returned no JSON-RPC message")
        value = messages[-1]
    if not isinstance(value, dict):
        raise FullstackMCPError("MCP response must be a JSON object")
    return value


def _http_post(
    url: str,
    body: bytes,
    headers: dict[str, str],
    *,
    timeout: int = HTTP_TIMEOUT_SECONDS,
    allow_empty: bool = False,
) -> tuple[dict[str, Any], dict[str, str], int]:
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")
    opener = urllib.request.build_opener(_NoRedirect())
    try:
        with opener.open(request, timeout=timeout) as response:
            status = int(response.status)
            raw = response.read(MAX_HTTP_BYTES + 1)
            response_headers = {key.lower(): value for key, value in response.headers.items()}
    except urllib.error.HTTPError as exc:
        raise FullstackMCPError(f"host rejected request (HTTP {exc.code})") from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise FullstackMCPError(f"host endpoint unavailable ({type(exc).__name__})") from exc
    if status < 200 or status >= 300 or len(raw) > MAX_HTTP_BYTES:
        raise FullstackMCPError("host returned invalid HTTP status or an oversized response")
    parsed = _decode_json_or_sse(raw)
    if not parsed and not allow_empty:
        raise FullstackMCPError("host returned an empty JSON-RPC response")
    return parsed, response_headers, status


def _config() -> dict[str, str]:
    server_url = _public_https_url(_required_env("HSO_FULLSTACK_MCP_SERVER_URL"), expected_path="/mcp")
    audience = _required_env("HSO_FULLSTACK_OIDC_AUDIENCE")
    if audience != server_url:
        raise FullstackMCPError("OAuth audience must exactly equal HSO_FULLSTACK_MCP_SERVER_URL")
    issuer = _public_https_url(_required_env("HSO_FULLSTACK_OIDC_ISSUER"))
    return {
        "server_url": server_url,
        "token_url": _public_https_url(_required_env("HSO_FULLSTACK_OIDC_TOKEN_URL")),
        "client_id": _required_env("HSO_FULLSTACK_OIDC_CLIENT_ID"),
        "client_secret": _required_env("HSO_FULLSTACK_OIDC_CLIENT_SECRET"),
        "audience": audience,
        "issuer": issuer,
        "expected_subject": _required_env("HSO_FULLSTACK_OIDC_EXPECTED_SUBJECT"),
        "receipt_hmac_key": _required_env("HSO_FULLSTACK_HOST_RECEIPT_HMAC_KEY"),
    }


def _obtain_token(config: dict[str, str]) -> str:
    form = urllib.parse.urlencode({
        "grant_type": "client_credentials",
        "client_id": config["client_id"],
        "client_secret": config["client_secret"],
        "audience": config["audience"],
        "scope": OAUTH_SCOPE,
    }).encode("utf-8")
    result, _, _ = _http_post(
        config["token_url"],
        form,
        {"Accept": "application/json", "Content-Type": "application/x-www-form-urlencoded"},
    )
    token = result.get("access_token")
    if not isinstance(token, str) or not token or str(result.get("token_type", "Bearer")).lower() != "bearer":
        raise FullstackMCPError("OAuth provider did not return a bearer access token")
    if not isinstance(result.get("expires_in"), (int, float)) or result["expires_in"] < 30:
        raise FullstackMCPError("OAuth token lifetime is missing or shorter than 30 seconds")
    granted = result.get("scope")
    if granted != OAUTH_SCOPE:
        raise FullstackMCPError("OAuth provider did not grant exactly the fullstack:invoke scope")
    return token


def _mcp_headers(token: str, protocol: str = MCP_PROTOCOL_VERSION, session_id: str | None = None) -> dict[str, str]:
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "MCP-Protocol-Version": protocol,
    }
    if session_id:
        headers["Mcp-Session-Id"] = session_id
    return headers


def _mcp_post(
    config: dict[str, str],
    token: str,
    message: dict[str, Any],
    *,
    session_id: str | None = None,
    protocol: str = MCP_PROTOCOL_VERSION,
    allow_empty: bool = False,
) -> tuple[dict[str, Any], dict[str, str], int]:
    body = json.dumps(message, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return _http_post(
        config["server_url"], body, _mcp_headers(token, protocol, session_id), allow_empty=allow_empty
    )


def _discover_tool(config: dict[str, str], token: str) -> tuple[str | None, str, list[dict[str, Any]]]:
    initialized, headers, _ = _mcp_post(config, token, {
        "jsonrpc": "2.0",
        "id": "hso-fullstack-initialize",
        "method": "initialize",
        "params": {
            "protocolVersion": MCP_PROTOCOL_VERSION,
            "capabilities": {},
            "clientInfo": {"name": "hso-fullstack-host-adapter", "version": "1.0.0"},
        },
    })
    if initialized.get("error") or not isinstance(initialized.get("result"), dict):
        raise FullstackMCPError("MCP initialize handshake failed")
    protocol = initialized["result"].get("protocolVersion")
    if protocol != MCP_PROTOCOL_VERSION:
        raise FullstackMCPError("MCP host did not negotiate the pinned protocol version")
    session_id = headers.get("mcp-session-id")
    _mcp_post(config, token, {
        "jsonrpc": "2.0", "method": "notifications/initialized"
    }, session_id=session_id, protocol=protocol, allow_empty=True)
    listed, _, _ = _mcp_post(config, token, {
        "jsonrpc": "2.0", "id": "hso-fullstack-tools-list",
        "method": "tools/list", "params": {},
    }, session_id=session_id, protocol=protocol)
    if listed.get("error") or not isinstance(listed.get("result"), dict):
        raise FullstackMCPError("MCP tools/list failed")
    tools = listed["result"].get("tools")
    if not isinstance(tools, list) or len(tools) != 1:
        raise FullstackMCPError("host must advertise exactly one MCP tool")
    tool = tools[0]
    if not isinstance(tool, dict) or tool.get("name") != TOOL_NAME:
        raise FullstackMCPError("host did not advertise the exact Fullstack invocation tool")
    schema = tool.get("inputSchema")
    if not isinstance(schema, dict) or not isinstance(schema.get("oneOf"), list) or len(schema["oneOf"]) != 2:
        raise FullstackMCPError("host MCP tool must advertise exactly two closed request variants")
    expected_index = {
        "operation", "plugin_id", "release_id", "plugin_version",
        "source_commit", "source_scope_digest_sha256",
    }
    expected_invoke = {
        "operation", "plugin_id", "release_id", "plugin_version", "source_commit",
        "source_scope_digest_sha256", "skill_id", "skill_sha256", "task_id", "task_type",
        "task", "target_scope", "authority", "request_digest_sha256", "idempotency_key",
        "target_ref", "approval_action_id", "approval_nonce_sha256",
    }
    observed = {}
    for variant in schema["oneOf"]:
        if not isinstance(variant, dict) or variant.get("type") != "object" or variant.get("additionalProperties") is not False:
            raise FullstackMCPError("each host MCP request variant must be a closed object schema")
        props = variant.get("properties")
        required = variant.get("required")
        if not isinstance(props, dict) or not isinstance(required, list) or set(required) != set(props):
            raise FullstackMCPError("host MCP request variant must require every allow-listed property")
        operation = props.get("operation", {}).get("const")
        if operation not in {"INDEX_STATUS", "INVOKE"}:
            raise FullstackMCPError("host MCP request variant has an unknown operation")
        observed[operation] = set(props)
    if observed != {"INDEX_STATUS": expected_index, "INVOKE": expected_invoke}:
        raise FullstackMCPError("host MCP tool schema differs from the exact index/invocation contract")
    return session_id, protocol, tools


def _call_tool(
    config: dict[str, str], token: str, session_id: str | None, protocol: str,
    arguments: dict[str, Any],
) -> tuple[dict[str, Any], str]:
    rpc_id = "hso-fullstack-" + uuid.uuid4().hex
    response, _, _ = _mcp_post(config, token, {
        "jsonrpc": "2.0",
        "id": rpc_id,
        "method": "tools/call",
        "params": {"name": TOOL_NAME, "arguments": arguments},
    }, session_id=session_id, protocol=protocol)
    if response.get("id") != rpc_id or response.get("error"):
        raise FullstackOutcomeUnknown("MCP tool call response ID/error is invalid; outcome requires manual reconciliation")
    result = response.get("result")
    if not isinstance(result, dict) or result.get("isError") is True:
        raise FullstackOutcomeUnknown("MCP tool call failed or returned an invalid result; do not retry")
    structured = result.get("structuredContent")
    if isinstance(structured, dict):
        return structured, rpc_id
    content = result.get("content")
    texts = [item.get("text") for item in content if isinstance(item, dict) and isinstance(item.get("text"), str)] if isinstance(content, list) else []
    if len(texts) != 1:
        raise FullstackOutcomeUnknown("MCP call did not return exactly one structured JSON result")
    try:
        parsed = json.loads(texts[0])
    except json.JSONDecodeError as exc:
        raise FullstackOutcomeUnknown("MCP call returned malformed JSON; do not retry") from exc
    if not isinstance(parsed, dict):
        raise FullstackOutcomeUnknown("MCP call result must be a JSON object")
    return parsed, rpc_id


def _verify_signed_host_receipt(
    response: dict[str, Any], *, operation: str, request_id: str,
    config: dict[str, str], expected: dict[str, Any], consume_nonce: bool,
    nonce_ledger_path: Path | None = None,
) -> dict[str, Any]:
    receipt = response.get("host_receipt")
    if not isinstance(receipt, dict):
        raise FullstackMCPError("host did not return a signed host_receipt")
    signature = receipt.get("signature")
    unsigned = {key: value for key, value in receipt.items() if key != "signature"}
    actual = hmac.new(
        config["receipt_hmac_key"].encode("utf-8"),
        canonical_json(unsigned).encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    if not isinstance(signature, str) or not hmac.compare_digest(signature, actual):
        raise FullstackMCPError("host receipt HMAC signature is invalid")
    required = {
        "receipt_version": "1.0.0",
        "host_id": HOST_ID,
        "action_id": ACTION_ID,
        "mcp_server_label": SERVER_LABEL,
        "operation": operation,
        "mcp_request_id": request_id,
        "plugin_id": PLUGIN_ID,
        "release_id": RELEASE_ID,
        "plugin_version": PLUGIN_VERSION,
        "source_commit": SOURCE_COMMIT,
        "source_scope_digest_sha256": SOURCE_SCOPE_DIGEST,
        "result_digest_sha256": sha256_json({key: value for key, value in response.items() if key != "host_receipt"}),
    }
    for key, value in expected.items():
        required[key] = value
    for key, value in required.items():
        if receipt.get(key) != value:
            raise FullstackMCPError(f"host receipt is not bound to expected {key}")
    for field in ("mcp_call_id", "host_request_id"):
        if not isinstance(receipt.get(field), str) or not receipt[field]:
            raise FullstackMCPError(f"host receipt is missing {field}")
    auth = receipt.get("auth_context")
    if not isinstance(auth, dict):
        raise FullstackMCPError("host receipt is missing verified OAuth auth_context")
    if auth.get("issuer") != config["issuer"]:
        raise FullstackMCPError("host receipt OAuth issuer does not match configured issuer")
    if auth.get("audience") != config["audience"]:
        raise FullstackMCPError("host receipt OAuth audience does not match MCP resource URL")
    if auth.get("subject") != config["expected_subject"]:
        raise FullstackMCPError("host receipt OAuth subject does not match configured machine identity")
    if auth.get("client_id") != config["client_id"]:
        raise FullstackMCPError("host receipt OAuth client identity does not match configured client")
    if auth.get("scopes") != [OAUTH_SCOPE]:
        raise FullstackMCPError("host receipt does not prove the exact least-privilege OAuth scope")
    nonce = receipt.get("nonce")
    if not isinstance(nonce, str) or len(nonce) < 24:
        raise FullstackMCPError("host receipt nonce is missing or too short")
    try:
        issued = datetime.fromisoformat(str(receipt["issued_at"]).replace("Z", "+00:00"))
        expires = datetime.fromisoformat(str(receipt["expires_at"]).replace("Z", "+00:00"))
    except (KeyError, ValueError) as exc:
        raise FullstackMCPError("host receipt issue/expiry time is invalid") from exc
    now = datetime.now(timezone.utc)
    if issued.tzinfo is None or expires.tzinfo is None or issued > now or expires <= now or expires <= issued:
        raise FullstackMCPError("host receipt is not currently valid")
    if (expires - issued).total_seconds() > 300:
        raise FullstackMCPError("host receipt validity window exceeds five minutes")
    if consume_nonce:
        if nonce_ledger_path is None:
            raise FullstackMCPError("durable host receipt nonce ledger path is required")
        _consume_nonce(nonce_ledger_path, nonce, expires.isoformat())
    return receipt


def _consume_nonce(path: Path, nonce: str, expires_at: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with sqlite3.connect(path, timeout=10) as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS consumed_host_receipt_nonces (
                    nonce TEXT PRIMARY KEY,
                    expires_at TEXT NOT NULL,
                    consumed_at TEXT NOT NULL
                )
            """)
            db.execute("DELETE FROM consumed_host_receipt_nonces WHERE expires_at < ?", (utc_now(),))
            db.execute(
                "INSERT INTO consumed_host_receipt_nonces VALUES (?, ?, ?)",
                (nonce, expires_at, utc_now()),
            )
            db.commit()
    except sqlite3.IntegrityError as exc:
        raise FullstackMCPError("host receipt nonce replay detected") from exc


def _base_identity() -> dict[str, Any]:
    return {
        "plugin_id": PLUGIN_ID,
        "release_id": RELEASE_ID,
        "plugin_version": PLUGIN_VERSION,
        "source_commit": SOURCE_COMMIT,
        "source_scope_digest_sha256": SOURCE_SCOPE_DIGEST,
    }


def _validate_index_result(response: dict[str, Any]) -> dict[str, Any]:
    if response.get("operation") != "INDEX_STATUS" or response.get("status") != "INDEXED":
        raise FullstackMCPError("host index operation did not return INDEXED")
    identity = response.get("plugin")
    if not isinstance(identity, dict):
        raise FullstackMCPError("host index response has no plugin identity")
    expected_identity = {
        "plugin_id": PLUGIN_ID,
        "plugin_key": PLUGIN_KEY,
        "version": PLUGIN_VERSION,
        "release_id": RELEASE_ID,
        "source_repository": SOURCE_REPOSITORY,
        "source_commit": SOURCE_COMMIT,
        "source_scope_digest_sha256": SOURCE_SCOPE_DIGEST,
    }
    if identity != expected_identity:
        raise FullstackMCPError("host index source identity differs from the canonical source pin")
    rows = response.get("skills")
    if not isinstance(rows, list):
        raise FullstackMCPError("host index response has no skill array")
    observed = {}
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("skill_id"), str):
            raise FullstackMCPError("host index contains an invalid skill record")
        skill_id = row["skill_id"]
        if skill_id in observed:
            raise FullstackMCPError("host index contains a duplicate skill ID")
        observed[skill_id] = row.get("skill_sha256")
    if observed != SKILL_HASHES:
        raise FullstackMCPError("host index skill IDs or digests do not match the canonical source manifest")
    return {"plugin": identity, "skill_count": len(observed), "index_id": response.get("index_id")}


def probe_fullstack_remote_host(_workspace: Path | None = None) -> dict[str, Any]:
    try:
        config = _config()
        _check_public_dns(urlsplit(config["server_url"]).hostname)
        _check_public_dns(urlsplit(config["token_url"]).hostname)
    except FullstackMCPError as exc:
        return {
            "status": "NOT_CONFIGURED",
            "host_id": HOST_ID,
            "evidence": str(exc),
            "billable_inference_performed": False,
        }
    try:
        token = _obtain_token(config)
        session_id, protocol, _ = _discover_tool(config, token)
        args = {"operation": "INDEX_STATUS", **_base_identity()}
        result, rpc_id = _call_tool(config, token, session_id, protocol, args)
        index = _validate_index_result(result)
        ledger = (_workspace / ".hso-fullstack-host-nonces.sqlite3") if _workspace else None
        _verify_signed_host_receipt(
            result, operation="INDEX_STATUS", request_id=rpc_id, config=config,
            expected={"request_digest_sha256": sha256_json(args)}, consume_nonce=bool(_workspace),
            nonce_ledger_path=ledger,
        )
        return {
            "status": "READY_WITH_LIMITATIONS",
            "host_id": HOST_ID,
            "server_label": SERVER_LABEL,
            "tool_name": TOOL_NAME,
            "allowed_tools": [TOOL_NAME],
            "oauth_scope": OAUTH_SCOPE,
            "audience_sha256": sha256_bytes(config["audience"].encode("utf-8")),
            "issuer": config["issuer"],
            "subject": config["expected_subject"],
            "source_commit": SOURCE_COMMIT,
            "source_scope_digest_sha256": SOURCE_SCOPE_DIGEST,
            "indexed_skill_count": index["skill_count"],
            "index_id": index["index_id"],
            "billable_inference_performed": False,
            "host_native_receipt_verified": True,
            "openai_responses_inference_used": False,
        }
    except FullstackMCPError as exc:
        return {
            "status": "UNAVAILABLE",
            "host_id": HOST_ID,
            "evidence": str(exc),
            "billable_inference_performed": False,
        }


def _validate_task(payload: dict[str, Any]) -> tuple[dict[str, Any], str]:
    if not isinstance(payload, dict):
        raise FullstackMCPError("invocation payload must be an object")
    required = {"task_id", "task_type", "task", "target_scope", "authority", "request_digest_sha256", "skill_id", "skill_sha256"}
    if set(payload) != required:
        raise FullstackMCPError("invocation payload fields must match the exact approved schema")
    skill_id = payload["skill_id"]
    if skill_id not in SKILL_HASHES or payload["skill_sha256"] != SKILL_HASHES[skill_id]:
        raise FullstackMCPError("skill ID or digest does not match the immutable canonical source pin")
    if payload["target_scope"] not in ALLOWED_TARGET_SCOPES:
        raise FullstackMCPError("only SYNTHETIC_NON_PRODUCTION_READ_ONLY target scope is allowed")
    if not isinstance(payload["task_id"], str) or not payload["task_id"] or len(payload["task_id"]) > 128:
        raise FullstackMCPError("task_id is missing or invalid")
    if not isinstance(payload["task_type"], str) or not payload["task_type"] or len(payload["task_type"]) > 128:
        raise FullstackMCPError("task_type is missing or invalid")
    if not isinstance(payload["task"], str) or not 40 <= len(payload["task"]) <= 12000:
        raise FullstackMCPError("task must be a bounded synthetic engineering task")
    if not isinstance(payload["authority"], str) or not payload["authority"]:
        raise FullstackMCPError("authority is missing")
    request = {"task": payload["task"], "task_type": payload["task_type"], "target_scope": payload["target_scope"]}
    expected_digest = sha256_json(request)
    if payload["request_digest_sha256"] != expected_digest:
        raise FullstackMCPError("task request digest does not match the exact invocation payload")
    args = {
        "operation": "INVOKE",
        **_base_identity(),
        "skill_id": skill_id,
        "skill_sha256": payload["skill_sha256"],
        "task_id": payload["task_id"],
        "task_type": payload["task_type"],
        "task": payload["task"],
        "target_scope": payload["target_scope"],
        "authority": payload["authority"],
        "request_digest_sha256": expected_digest,
    }
    return args, expected_digest


def _validate_approval(
    context: dict[str, Any], *, args: dict[str, Any], target_path: str,
    config: dict[str, str], nonce_ledger_path: Path,
) -> dict[str, Any]:
    if context.get("approval_verified") is not True:
        raise FullstackMCPError("HSO runtime has not authenticated the GOV-01 approval receipt")
    receipt = context.get("approval_receipt")
    if not isinstance(receipt, dict):
        raise FullstackMCPError("GOV-01 approval receipt is missing")
    expected = {
        "action_id": ACTION_ID,
        "plugin_id": PLUGIN_ID,
        "plugin_release_id": RELEASE_ID,
        "plugin_version": PLUGIN_VERSION,
        "plugin_source_commit": SOURCE_COMMIT,
        "source_scope_digest_sha256": SOURCE_SCOPE_DIGEST,
        "mcp_server_label": SERVER_LABEL,
        "mcp_tool_name": TOOL_NAME,
        "mcp_server_url_sha256": sha256_bytes(config["server_url"].encode("utf-8")),
        "tool_arguments_sha256": sha256_json(args),
        "skill_id": args["skill_id"],
        "skill_sha256": args["skill_sha256"],
        "task_id": args["task_id"],
        "request_digest_sha256": args["request_digest_sha256"],
        "target_path": target_path,
        "authority": args["authority"],
        "idempotency_key": args["idempotency_key"],
        "target_ref": args["target_ref"],
        "approval_action_id": args["approval_action_id"],
        "approval_nonce_sha256": args["approval_nonce_sha256"],
    }
    for key, value in expected.items():
        if receipt.get(key) != value:
            raise FullstackMCPError(f"GOV-01 approval is not bound to expected {key}")
    nonce = receipt.get("nonce")
    if not isinstance(nonce, str) or len(nonce) < 24:
        raise FullstackMCPError("GOV-01 approval nonce is missing or too short")
    try:
        issued = datetime.fromisoformat(str(receipt["issued_at"]).replace("Z", "+00:00"))
        expires = datetime.fromisoformat(str(receipt["expires_at"]).replace("Z", "+00:00"))
    except (KeyError, ValueError) as exc:
        raise FullstackMCPError("GOV-01 approval issue/expiry timestamp is invalid") from exc
    now = datetime.now(timezone.utc)
    if issued.tzinfo is None or expires.tzinfo is None or issued > now or expires <= now or expires <= issued:
        raise FullstackMCPError("GOV-01 approval is expired or has invalid time bounds")
    if (expires - issued).total_seconds() > 900:
        raise FullstackMCPError("GOV-01 approval validity window exceeds 15 minutes")
    _consume_nonce(nonce_ledger_path, "approval:" + nonce, expires.isoformat())
    return receipt


def _safe_target_path(workspace: Path, target_path: str) -> tuple[Path, Path]:
    part = Path(target_path)
    if not target_path or part.is_absolute() or any(piece in {"", ".", ".."} for piece in part.parts):
        raise FullstackMCPError("artifact target must be a safe relative path")
    root = workspace.resolve()
    current = root
    for piece in part.parts:
        current = current / piece
        if current.is_symlink():
            raise FullstackMCPError("artifact target cannot traverse symlinks")
    target = current.resolve(strict=False)
    try:
        target.relative_to(root)
    except ValueError as exc:
        raise FullstackMCPError("artifact target escapes the HSO workspace") from exc
    if target.exists():
        raise FullstackMCPError("create-only evidence target already exists; refusing dispatch/overwrite")
    return root, target


def _write_exact_target(workspace: Path, target_path: str, artifact: bytes) -> dict[str, Any]:
    root, target = _safe_target_path(workspace, target_path)
    if len(artifact) > MAX_ARTIFACT_BYTES:
        raise FullstackMCPError("invocation artifact exceeds the output size limit")
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as stream:
        stream.write(artifact)
        stream.flush()
        os.fsync(stream.fileno())
    written = target.read_bytes()
    expected = sha256_bytes(artifact)
    observed = sha256_bytes(written)
    if not hmac.compare_digest(expected, observed):
        raise FullstackMCPError("exact-target read-back SHA-256 does not match the written artifact")
    return {"target_path": str(target.relative_to(root)), "sha256": expected, "readback_sha256": observed}


def invoke_fullstack_engineering_skill(
    workspace: Path, target_path: str, payload: dict[str, Any], context: dict[str, Any]
) -> dict[str, Any]:
    config = _config()
    _check_public_dns(urlsplit(config["server_url"]).hostname)
    _check_public_dns(urlsplit(config["token_url"]).hostname)
    nonce_db = context.get("nonce_ledger_path")
    if not isinstance(nonce_db, str) or not nonce_db:
        raise FullstackMCPError("durable HSO nonce_ledger_path is required")
    nonce_ledger_path = Path(nonce_db)
    args, request_digest = _validate_task(payload)
    # Reject an invalid or pre-existing evidence target before any remote dispatch.
    _safe_target_path(workspace, target_path)
    if context.get("approval_verified") is not True:
        raise FullstackMCPError("HSO runtime has not authenticated the GOV-01 approval receipt")
    idempotency_key = context.get("idempotency_key")
    if not isinstance(idempotency_key, str) or not 8 <= len(idempotency_key) <= 200:
        raise FullstackMCPError("HSO idempotency key is missing or invalid")
    approval_receipt = context.get("approval_receipt")
    if not isinstance(approval_receipt, dict):
        raise FullstackMCPError("GOV-01 approval receipt is missing")
    approval_nonce = approval_receipt.get("nonce")
    if not isinstance(approval_nonce, str) or len(approval_nonce) < 24:
        raise FullstackMCPError("GOV-01 approval nonce is missing or too short")
    args.update({
        "idempotency_key": idempotency_key,
        "target_ref": target_path,
        "approval_action_id": ACTION_ID,
        "approval_nonce_sha256": sha256_bytes(approval_nonce.encode("utf-8")),
    })
    approval = _validate_approval(context, args=args, target_path=target_path,
                                  config=config, nonce_ledger_path=nonce_ledger_path)
    token = _obtain_token(config)
    session_id, protocol, _ = _discover_tool(config, token)
    try:
        response, rpc_id = _call_tool(config, token, session_id, protocol, args)
    except FullstackOutcomeUnknown:
        raise
    except FullstackMCPError as exc:
        raise FullstackOutcomeUnknown("MCP dispatch may have occurred; mark OUTCOME_UNKNOWN and reconcile manually") from exc
    if response.get("operation") != "INVOKE" or response.get("status") != "COMPLETED":
        raise FullstackOutcomeUnknown("host did not confirm a completed invocation; do not retry")
    if response.get("plugin") != {
        "plugin_id": PLUGIN_ID, "plugin_key": PLUGIN_KEY, "version": PLUGIN_VERSION,
        "release_id": RELEASE_ID, "source_repository": SOURCE_REPOSITORY,
        "source_commit": SOURCE_COMMIT, "source_scope_digest_sha256": SOURCE_SCOPE_DIGEST,
    }:
        raise FullstackMCPError("host invocation result source identity differs from the canonical source pin")
    if response.get("skill_id") != args["skill_id"] or response.get("skill_sha256") != args["skill_sha256"]:
        raise FullstackMCPError("host invoked a different skill or skill digest")
    if (response.get("task_id") != args["task_id"]
            or response.get("request_digest_sha256") != request_digest
            or response.get("idempotency_key") != args["idempotency_key"]
            or response.get("target_ref") != target_path):
        raise FullstackMCPError("host invocation response is not bound to this exact task, idempotency key and target")
    output = response.get("output")
    if not isinstance(output, str) or not output.strip() or len(output) > MAX_OUTPUT_CHARS:
        raise FullstackOutcomeUnknown("host invocation output is empty or oversized; outcome needs reconciliation")
    output_digest = sha256_bytes(output.encode("utf-8"))
    if response.get("output_sha256") != output_digest:
        raise FullstackMCPError("host output digest does not match the returned output bytes")
    receipt = _verify_signed_host_receipt(
        response, operation="INVOKE", request_id=rpc_id, config=config,
        expected={
            "skill_id": args["skill_id"], "skill_sha256": args["skill_sha256"],
            "task_id": args["task_id"], "request_digest_sha256": request_digest,
            "idempotency_key": args["idempotency_key"], "target_ref": target_path,
            "approval_action_id": ACTION_ID,
            "result_digest_sha256": sha256_json({key: value for key, value in response.items() if key != "host_receipt"}),
            "target_path": target_path,
            "approval_nonce_sha256": sha256_bytes(str(approval["nonce"]).encode("utf-8")),
        },
        consume_nonce=True,
        nonce_ledger_path=nonce_ledger_path,
    )
    artifact = {
        "artifact_schema_version": "1.0.0",
        "host": HOST_ID,
        "action_id": ACTION_ID,
        "plugin": _base_identity() | {"plugin_key": PLUGIN_KEY, "source_repository": SOURCE_REPOSITORY},
        "skill": {"skill_id": args["skill_id"], "skill_sha256": args["skill_sha256"]},
        "request": {"task_id": args["task_id"], "task_type": args["task_type"],
                    "request_digest_sha256": request_digest, "target_scope": args["target_scope"],
                    "idempotency_key": args["idempotency_key"], "target_ref": target_path},
        "host_output": output,
        "host_output_sha256": output_digest,
        "host_receipt": receipt,
        "gov01_approval": {
            "approver": approval.get("approver"),
            "nonce_sha256": sha256_bytes(str(approval["nonce"]).encode("utf-8")),
            "issued_at": approval.get("issued_at"),
            "expires_at": approval.get("expires_at"),
        },
        "verification": {
            "oauth_issuer_audience_subject_scope_verified_from_signed_host_receipt": True,
            "host_receipt_hmac_verified": True,
            "mcp_tool_discovery_exact": True,
            "mcp_call_completed": True,
            "source_pin_verified_by_host_index_identity": True,
            "skill_digest_verified_by_host_index_identity": True,
        },
        "target_readback": "PENDING_HSO_RUNTIME_INDEPENDENT_READBACK",
    }
    serialized = (json.dumps(artifact, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    # Single create-only write followed by exact-byte read-back. The digest is returned
    # to HSO; it is not embedded in the artifact whose own digest it would change.
    target = _write_exact_target(workspace, target_path, serialized)
    return {
        "target_path": target["target_path"],
        "sha256": target["sha256"],
        "observed_sha256": target["readback_sha256"],
        "created": True,
        "no_op": False,
        "host": HOST_ID,
        "action_id": ACTION_ID,
        "mcp_call_id": receipt.get("mcp_call_id"),
        "host_request_id": receipt.get("host_request_id"),
        "skill_id": args["skill_id"],
        "skill_sha256": args["skill_sha256"],
        "request_digest_sha256": request_digest,
        "result_digest_sha256": output_digest,
        "verification": "HOST_RECEIPT_AND_EXACT_TARGET_READBACK_VERIFIED",
    }
