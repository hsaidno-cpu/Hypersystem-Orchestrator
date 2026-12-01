"""Fail-closed tests for the authenticated Fullstack HSO MCP adapter."""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from tools import fullstack_remote_mcp_adapter as adapter


def signed_receipt(config, response, *, operation, rpc_id, expected):
    now = datetime.now(timezone.utc)
    receipt = {
        "receipt_version": "1.0.0",
        "host_id": adapter.HOST_ID,
        "action_id": adapter.ACTION_ID,
        "mcp_server_label": adapter.SERVER_LABEL,
        "operation": operation,
        "mcp_request_id": rpc_id,
        "mcp_call_id": "mcp-call-" + rpc_id,
        "host_request_id": "host-request-" + rpc_id,
        "plugin_id": adapter.PLUGIN_ID,
        "release_id": adapter.RELEASE_ID,
        "plugin_version": adapter.PLUGIN_VERSION,
        "source_commit": adapter.SOURCE_COMMIT,
        "source_scope_digest_sha256": adapter.SOURCE_SCOPE_DIGEST,
        "result_digest_sha256": adapter.sha256_json({k:v for k,v in response.items() if k!="host_receipt"}),
        "auth_context": {
            "issuer": config["issuer"], "audience": config["audience"],
            "subject": config["expected_subject"], "client_id": config["client_id"],
            "scopes": [adapter.OAUTH_SCOPE],
        },
        "nonce": "n" * 32,
        "issued_at": now.isoformat().replace("+00:00","Z"),
        "expires_at": (now + timedelta(minutes=2)).isoformat().replace("+00:00","Z"),
        **expected,
    }
    receipt["signature"] = hmac.new(
        config["receipt_hmac_key"].encode(),
        adapter.canonical_json(receipt).encode(),
        hashlib.sha256,
    ).hexdigest()
    return receipt


class FullstackAdapterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.config = {
            "server_url":"https://fullstack.example.test/mcp",
            "token_url":"https://identity.example.test/oauth/token",
            "client_id":"hso-fullstack-test-client",
            "client_secret":"not-a-real-secret",
            "audience":"https://fullstack.example.test/mcp",
            "issuer":"https://identity.example.test/",
            "expected_subject":"hso-fullstack-test-subject",
            "receipt_hmac_key":"test-only-host-receipt-key-32-bytes-minimum",
        }
        self.env = {
            "HSO_FULLSTACK_MCP_SERVER_URL": self.config["server_url"],
            "HSO_FULLSTACK_OIDC_TOKEN_URL": self.config["token_url"],
            "HSO_FULLSTACK_OIDC_CLIENT_ID": self.config["client_id"],
            "HSO_FULLSTACK_OIDC_CLIENT_SECRET": self.config["client_secret"],
            "HSO_FULLSTACK_OIDC_AUDIENCE": self.config["audience"],
            "HSO_FULLSTACK_OIDC_ISSUER": self.config["issuer"],
            "HSO_FULLSTACK_OIDC_EXPECTED_SUBJECT": self.config["expected_subject"],
            "HSO_FULLSTACK_HOST_RECEIPT_HMAC_KEY": self.config["receipt_hmac_key"],
        }

    def tearDown(self):
        self.temp.cleanup()

    def tool_schema(self):
        base = {
            "plugin_id":{"type":"string"},
            "release_id":{"type":"string"},
            "plugin_version":{"type":"string"},
            "source_commit":{"type":"string"},
            "source_scope_digest_sha256":{"type":"string"},
        }
        index = {
            "type":"object",
            "additionalProperties":False,
            "required":["operation",*base.keys()],
            "properties":{"operation":{"const":"INDEX_STATUS"},**base},
        }
        invoke = {
            "type":"object",
            "additionalProperties":False,
            "required":[
                "operation",*base.keys(),"skill_id","skill_sha256","task_id","task_type",
                "task","target_scope","authority","request_digest_sha256","idempotency_key",
                "target_ref","approval_action_id","approval_nonce_sha256",
            ],
            "properties":{
                "operation":{"const":"INVOKE"},**base,
                "skill_id":{"type":"string"},"skill_sha256":{"type":"string"},
                "task_id":{"type":"string"},"task_type":{"type":"string"},"task":{"type":"string"},
                "target_scope":{"type":"string"},"authority":{"type":"string"},
                "request_digest_sha256":{"type":"string"},"idempotency_key":{"type":"string"},
                "target_ref":{"type":"string"},"approval_action_id":{"type":"string"},
                "approval_nonce_sha256":{"type":"string"},
            },
        }
        return {"oneOf":[index,invoke]}

    def rpc_discovery(self, names=None):
        tool_names = names or [adapter.TOOL_NAME]
        return (
            {"result":{"protocolVersion":adapter.MCP_PROTOCOL_VERSION}},
            {"mcp-session-id":"session-1"},
            200,
        ), (
            {"result":{"tools":[{"name":name,"inputSchema":self.tool_schema()} for name in tool_names]}},
            {},
            200,
        )

    def index_result(self, rpc_id="hso-fullstack-index"):
        result = {
            "operation":"INDEX_STATUS",
            "status":"INDEXED",
            "plugin":{
                "plugin_id":adapter.PLUGIN_ID, "plugin_key":adapter.PLUGIN_KEY,
                "version":adapter.PLUGIN_VERSION, "release_id":adapter.RELEASE_ID,
                "source_repository":adapter.SOURCE_REPOSITORY,
                "source_commit":adapter.SOURCE_COMMIT,
                "source_scope_digest_sha256":adapter.SOURCE_SCOPE_DIGEST,
            },
            "skills":[{"skill_id":key,"skill_sha256":value} for key,value in sorted(adapter.SKILL_HASHES.items())],
            "index_id":"index-test-001",
        }
        args={"operation":"INDEX_STATUS",**adapter._base_identity()}
        result["host_receipt"]=signed_receipt(
            self.config,result,operation="INDEX_STATUS",rpc_id=rpc_id,
            expected={"request_digest_sha256":adapter.sha256_json(args)},
        )
        return result

    def test_hso_runtime_trusts_handler_but_does_not_register_live_capability(self):
        from tools import hso_super_orchestrator as runtime
        self.assertIn("fullstack_remote_mcp_skill_invoke", runtime.HANDLERS)
        self.assertEqual(
            runtime.TRUSTED_ADAPTERS["fullstack_remote_mcp_skill_invoke"],
            "builtin.hso.fullstack-remote-mcp",
        )
        registry=json.loads(runtime.CAPABILITIES_PATH.read_text(encoding="utf-8"))
        self.assertFalse(any(
            item.get("capability_id") == adapter.ACTION_ID
            for item in registry["capabilities"]
        ))

    def test_missing_host_configuration_is_not_configured_without_network(self):
        with patch.dict(os.environ, {}, clear=True), patch.object(adapter, "_obtain_token") as token:
            result=adapter.probe_fullstack_remote_host(self.root)
        self.assertEqual(result["status"],"NOT_CONFIGURED")
        token.assert_not_called()

    def test_oauth_audience_must_exactly_match_mcp_resource(self):
        env=dict(self.env, HSO_FULLSTACK_OIDC_AUDIENCE="https://wrong.example.test/mcp")
        with patch.dict(os.environ,env,clear=True):
            with self.assertRaisesRegex(adapter.FullstackMCPError,"audience must exactly equal"):
                adapter._config()

    def test_oauth_token_uses_exact_client_scope_and_audience(self):
        with patch.dict(os.environ,self.env,clear=True), patch.object(
            adapter,"_http_post",
            return_value=({"access_token":"ephemeral","token_type":"Bearer","expires_in":180,"scope":"fullstack:invoke"},{},200),
        ) as post:
            token=adapter._obtain_token(adapter._config())
        self.assertEqual(token,"ephemeral")
        body=post.call_args.args[1].decode()
        self.assertIn("grant_type=client_credentials",body)
        self.assertIn("scope=fullstack%3Ainvoke",body)
        self.assertIn("audience=https%3A%2F%2Ffullstack.example.test%2Fmcp",body)
        self.assertNotIn("ephemeral",body)

    def test_oauth_rejects_extra_scope(self):
        with patch.dict(os.environ,self.env,clear=True), patch.object(
            adapter,"_http_post",
            return_value=({"access_token":"ephemeral","token_type":"Bearer","expires_in":180,"scope":"fullstack:invoke admin:write"},{},200),
        ):
            with self.assertRaisesRegex(adapter.FullstackMCPError,"exactly the fullstack:invoke scope"):
                adapter._obtain_token(adapter._config())

    def test_tool_discovery_rejects_extra_or_wrong_tool(self):
        init,listed=self.rpc_discovery(names=[adapter.TOOL_NAME,"admin_shell"])
        with patch.object(adapter,"_mcp_post",side_effect=[init,({"result":{"jsonrpc":"2.0"}},{},202),listed]):
            with self.assertRaisesRegex(adapter.FullstackMCPError,"exactly one MCP tool"):
                adapter._discover_tool(self.config,"short-token")

    def test_host_index_requires_exact_19_skill_digests(self):
        result=self.index_result()
        index=adapter._validate_index_result(result)
        self.assertEqual(index["skill_count"],19)
        mutated=dict(result)
        mutated["skills"]=mutated["skills"][:-1]
        with self.assertRaisesRegex(adapter.FullstackMCPError,"do not match"):
            adapter._validate_index_result(mutated)

    def test_host_receipt_verifies_issuer_audience_subject_scope_signature(self):
        result=self.index_result()
        receipt=adapter._verify_signed_host_receipt(
            result,operation="INDEX_STATUS",request_id="hso-fullstack-index",
            config=self.config,expected={"request_digest_sha256":adapter.sha256_json({"operation":"INDEX_STATUS",**adapter._base_identity()})},
            consume_nonce=False,
        )
        self.assertEqual(receipt["auth_context"]["scopes"],[adapter.OAUTH_SCOPE])
        bad=dict(result)
        bad["host_receipt"]=dict(result["host_receipt"],signature="0"*64)
        with self.assertRaisesRegex(adapter.FullstackMCPError,"HMAC signature is invalid"):
            adapter._verify_signed_host_receipt(
                bad,operation="INDEX_STATUS",request_id="hso-fullstack-index",
                config=self.config,expected={},consume_nonce=False,
            )

    def test_receipt_nonce_replay_is_rejected(self):
        result=self.index_result()
        ledger=self.root/"nonce.sqlite3"
        expected={"request_digest_sha256":adapter.sha256_json({"operation":"INDEX_STATUS",**adapter._base_identity()})}
        adapter._verify_signed_host_receipt(result,operation="INDEX_STATUS",request_id="hso-fullstack-index",
            config=self.config,expected=expected,consume_nonce=True,nonce_ledger_path=ledger)
        with self.assertRaisesRegex(adapter.FullstackMCPError,"nonce replay"):
            adapter._verify_signed_host_receipt(result,operation="INDEX_STATUS",request_id="hso-fullstack-index",
                config=self.config,expected=expected,consume_nonce=True,nonce_ledger_path=ledger)

    def test_probe_returns_ready_only_after_exact_host_index_and_receipt(self):
        init,listed=self.rpc_discovery()
        index=self.index_result(rpc_id="hso-fullstack-index")
        with patch.dict(os.environ,self.env,clear=True), \
             patch.object(adapter,"_check_public_dns"), \
             patch.object(adapter,"_obtain_token",return_value="short-lived-token"), \
             patch.object(adapter,"_mcp_post",side_effect=[init,({"result":{"jsonrpc":"2.0"}},{},202),listed]), \
             patch.object(adapter,"_call_tool",return_value=(index,"hso-fullstack-index")):
            result=adapter.probe_fullstack_remote_host(self.root)
        self.assertEqual(result["status"],"READY_WITH_LIMITATIONS")
        self.assertEqual(result["indexed_skill_count"],19)
        self.assertFalse(result["billable_inference_performed"])
        self.assertTrue(result["host_native_receipt_verified"])

    def payload(self):
        skill_id="backend-api-engineering"
        task="Design a synthetic read-only JSON API contract and identify validation, error and pagination risks."
        task_type="fullstack.api.contract_review"
        scope="SYNTHETIC_NON_PRODUCTION_READ_ONLY"
        req={"task":task,"task_type":task_type,"target_scope":scope}
        return {
            "task_id":"TASK-FULLSTACK-001","task_type":task_type,"task":task,
            "target_scope":scope,"authority":"GOV01_APPROVED_SANDBOX",
            "request_digest_sha256":adapter.sha256_json(req),
            "skill_id":skill_id,"skill_sha256":adapter.SKILL_HASHES[skill_id],
        }

    def approval(self,payload,target_path,config):
        args,digest=adapter._validate_task(payload)
        idempotency_key="idempotency-fullstack-test-001"
        nonce="a"*32
        args.update({
            "idempotency_key":idempotency_key,
            "target_ref":target_path,
            "approval_action_id":adapter.ACTION_ID,
            "approval_nonce_sha256":adapter.sha256_bytes(nonce.encode()),
        })
        now=datetime.now(timezone.utc)
        return {
            "action_id":adapter.ACTION_ID,"plugin_id":adapter.PLUGIN_ID,
            "plugin_release_id":adapter.RELEASE_ID,"plugin_version":adapter.PLUGIN_VERSION,
            "plugin_source_commit":adapter.SOURCE_COMMIT,
            "source_scope_digest_sha256":adapter.SOURCE_SCOPE_DIGEST,
            "mcp_server_label":adapter.SERVER_LABEL,"mcp_tool_name":adapter.TOOL_NAME,
            "mcp_server_url_sha256":adapter.sha256_bytes(config["server_url"].encode()),
            "tool_arguments_sha256":adapter.sha256_json(args),
            "skill_id":payload["skill_id"],"skill_sha256":payload["skill_sha256"],
            "task_id":payload["task_id"],"request_digest_sha256":digest,
            "target_path":target_path,"target_ref":target_path,
            "idempotency_key":idempotency_key,"approval_action_id":adapter.ACTION_ID,
            "approval_nonce_sha256":adapter.sha256_bytes(nonce.encode()),
            "authority":payload["authority"],
            "nonce":nonce,"approver":"hsaidno-cpu",
            "issued_at":now.isoformat().replace("+00:00","Z"),
            "expires_at":(now+timedelta(minutes=3)).isoformat().replace("+00:00","Z"),
        }

    def test_invocation_rejects_without_runtime_verified_approval(self):
        payload=self.payload()
        with patch.dict(os.environ,self.env,clear=True),patch.object(adapter,"_check_public_dns"),patch.object(adapter,"_obtain_token") as token:
            with self.assertRaisesRegex(adapter.FullstackMCPError,"has not authenticated"):
                adapter.invoke_fullstack_engineering_skill(self.root,"receipts/one.json",payload,
                    {"approval_verified":False,"idempotency_key":"idempotency-negative-approval-001","nonce_ledger_path":str(self.root/"nonce.db")})
        token.assert_not_called()

    def test_invocation_rejects_wrong_skill_digest_before_dispatch(self):
        payload=self.payload()
        payload["skill_sha256"]="0"*64
        with patch.dict(os.environ,self.env,clear=True),patch.object(adapter,"_check_public_dns"):
            with self.assertRaisesRegex(adapter.FullstackMCPError,"immutable canonical source pin"):
                adapter.invoke_fullstack_engineering_skill(self.root,"receipts/one.json",payload,
                    {"approval_verified":True,"approval_receipt":{},"nonce_ledger_path":str(self.root/"nonce.db")})

    def test_invocation_writes_once_and_returns_verified_exact_target_readback(self):
        payload=self.payload()
        target_path="receipts/fullstack-invocation.json"
        approval=self.approval(payload,target_path,self.config)
        context={
            "approval_verified":True,
            "approval_receipt":approval,
            "idempotency_key":"idempotency-fullstack-test-001",
            "nonce_ledger_path":str(self.root/"durable-nonces.sqlite3"),
        }
        args,digest=adapter._validate_task(payload)
        output="Synthetic API contract review: validate inputs, bound pagination and normalize errors."
        response={
            "operation":"INVOKE",
            "status":"COMPLETED",
            "plugin":{
                "plugin_id":adapter.PLUGIN_ID,"plugin_key":adapter.PLUGIN_KEY,
                "version":adapter.PLUGIN_VERSION,"release_id":adapter.RELEASE_ID,
                "source_repository":adapter.SOURCE_REPOSITORY,
                "source_commit":adapter.SOURCE_COMMIT,
                "source_scope_digest_sha256":adapter.SOURCE_SCOPE_DIGEST,
            },
            "skill_id":payload["skill_id"],
            "skill_sha256":payload["skill_sha256"],
            "task_id":payload["task_id"],
            "request_digest_sha256":digest,
            "idempotency_key":context["idempotency_key"],
            "target_ref":target_path,
            "output":output,
            "output_sha256":adapter.sha256_bytes(output.encode()),
        }
        rpc_id="hso-fullstack-call-e2e-001"
        response["host_receipt"]=signed_receipt(
            self.config,response,operation="INVOKE",rpc_id=rpc_id,
            expected={
                "skill_id":payload["skill_id"],"skill_sha256":payload["skill_sha256"],
                "task_id":payload["task_id"],"request_digest_sha256":digest,
                "target_path":target_path,"target_ref":target_path,
                "idempotency_key":context["idempotency_key"],
                "approval_action_id":adapter.ACTION_ID,
                "approval_nonce_sha256":adapter.sha256_bytes(approval["nonce"].encode()),
            },
        )
        with patch.dict(os.environ,self.env,clear=True), patch.object(adapter,"_check_public_dns"), patch.object(adapter,"_obtain_token",return_value="ephemeral-host-token"), patch.object(adapter,"_discover_tool",return_value=("session-1",adapter.MCP_PROTOCOL_VERSION,[{"name":adapter.TOOL_NAME}])), patch.object(adapter,"_call_tool",return_value=(response,rpc_id)) as call:
            result=adapter.invoke_fullstack_engineering_skill(self.root,target_path,payload,context)
        call.assert_called_once()
        target=self.root/target_path
        self.assertTrue(target.is_file())
        self.assertEqual(result["target_path"],target_path)
        self.assertEqual(result["sha256"],hashlib.sha256(target.read_bytes()).hexdigest())
        self.assertEqual(result["sha256"],result["observed_sha256"])
        self.assertEqual(result["verification"],"HOST_RECEIPT_AND_EXACT_TARGET_READBACK_VERIFIED")
        artifact=json.loads(target.read_text(encoding="utf-8"))
        self.assertEqual(artifact["host_output"],output)
        self.assertEqual(artifact["target_readback"],"PENDING_HSO_RUNTIME_INDEPENDENT_READBACK")
        self.assertFalse((self.root/(target_path+".final")).exists())

    def test_existing_target_is_rejected_before_remote_dispatch(self):
        payload=self.payload()
        target_path="receipts/existing.json"
        (self.root/"receipts").mkdir()
        (self.root/target_path).write_text("keep",encoding="utf-8")
        approval=self.approval(payload,target_path,self.config)
        context={
            "approval_verified":True,
            "approval_receipt":approval,
            "idempotency_key":"idempotency-fullstack-test-001",
            "nonce_ledger_path":str(self.root/"durable-nonces.sqlite3"),
        }
        with patch.dict(os.environ,self.env,clear=True), \
             patch.object(adapter,"_check_public_dns"), \
             patch.object(adapter,"_obtain_token") as token, \
             patch.object(adapter,"_call_tool") as call:
            with self.assertRaisesRegex(adapter.FullstackMCPError,"already exists"):
                adapter.invoke_fullstack_engineering_skill(self.root,target_path,payload,context)
        token.assert_not_called()
        call.assert_not_called()

    def test_safe_target_refuses_traversal_and_readback_detects_exact_bytes(self):
        with self.assertRaisesRegex(adapter.FullstackMCPError,"safe relative path"):
            adapter._write_exact_target(self.root,"../outside.json",b"{}")
        result=adapter._write_exact_target(self.root,"receipts/readback.json",b"{\"ok\":true}\n")
        self.assertEqual(result["sha256"],result["readback_sha256"])
        with self.assertRaisesRegex(adapter.FullstackMCPError,"already exists"):
            adapter._write_exact_target(self.root,"receipts/readback.json",b"{}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
