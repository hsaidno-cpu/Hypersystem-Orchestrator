import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "supabase" / "functions" / "runtime-source-manifest.json"
EXPECTED_FUNCTIONS = {"hso-notion-webhook", "hso-github-webhook", "hso-reconcile", "hso-atlas-reconcile", "hso-migration-watchdog", "hso-decision-engine"}
EXPECTED_FILES_BY_FUNCTION = {
    "hso-atlas-reconcile": {
        "supabase/functions/hso-atlas-reconcile/deno.json",
        "supabase/functions/hso-atlas-reconcile/index.ts",
    },
    "hso-decision-engine": {
        "supabase/functions/hso-decision-engine/deno.json",
        "supabase/functions/hso-decision-engine/index.ts",
        "supabase/functions/hso-decision-engine/policy.mjs",
    },
    "hso-github-webhook": {
        "supabase/functions/hso-github-webhook/deno.json",
        "supabase/functions/hso-github-webhook/index.ts",
    },
    "hso-migration-watchdog": {
        "supabase/functions/hso-migration-watchdog/core.ts",
        "supabase/functions/hso-migration-watchdog/deno.json",
        "supabase/functions/hso-migration-watchdog/index.ts",
    },
    "hso-notion-webhook": {
        "supabase/functions/hso-notion-webhook/deno.json",
        "supabase/functions/hso-notion-webhook/index.ts",
    },
    "hso-reconcile": {
        "supabase/functions/hso-reconcile/deno.json",
        "supabase/functions/hso-reconcile/index.ts",
    },
}

class HsoRuntimeSourceManifestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_manifest_covers_every_active_runtime_function(self):
        functions = self.manifest["functions"]
        self.assertEqual({item["slug"] for item in functions}, EXPECTED_FUNCTIONS)
        self.assertEqual(len(functions), len(EXPECTED_FUNCTIONS))
        for item in functions:
            self.assertEqual(item["deployed_status"], "ACTIVE")
            self.assertGreater(item["deployed_version"], 0)
            self.assertRegex(item["deployed_bundle_sha256"], r"^[a-f0-9]{64}$")

    def test_manifest_contains_exact_independently_declared_file_set(self):
        observed = {
            function["slug"]: {item["path"] for item in function["files"]}
            for function in self.manifest["functions"]
        }
        self.assertEqual(set(observed), EXPECTED_FUNCTIONS)
        self.assertEqual(observed, EXPECTED_FILES_BY_FUNCTION)

        all_paths = [
            item["path"]
            for function in self.manifest["functions"]
            for item in function["files"]
        ]
        self.assertEqual(len(all_paths), len(set(all_paths)))

    def test_every_captured_file_matches_sha256_git_blob_sha_and_size(self):
        seen = set()
        for function in self.manifest["functions"]:
            for item in function["files"]:
                relative = item["path"]
                self.assertNotIn(relative, seen)
                seen.add(relative)
                path = (ROOT / relative).resolve()
                self.assertTrue(path.is_relative_to(ROOT.resolve()))
                self.assertTrue(path.is_file(), relative)
                content = path.read_bytes()
                self.assertEqual(len(content), item["size_bytes"], relative)
                self.assertEqual(hashlib.sha256(content).hexdigest(), item["sha256"], relative)
                git_object = b"blob " + str(len(content)).encode("ascii") + b"\0" + content
                self.assertEqual(hashlib.sha1(git_object).hexdigest(), item["git_blob_sha"], relative)

    def test_source_paths_are_unique_and_confined_to_their_function(self):
        for function in self.manifest["functions"]:
            for item in function["files"]:
                path = Path(item["path"])
                self.assertFalse(path.is_absolute())
                self.assertNotIn("..", path.parts)
                self.assertEqual(path.parts[:2], ("supabase", "functions"))
                self.assertEqual(path.parts[2], function["slug"])

    def test_decision_engine_config_matches_internal_authentication(self):
        config = (ROOT / "supabase" / "config.toml").read_text(encoding="utf-8")
        decision = (ROOT / "supabase" / "functions" / "hso-decision-engine" / "index.ts").read_text(encoding="utf-8")
        self.assertIn("[functions.hso-decision-engine]\nverify_jwt = false", config)
        self.assertIn("x-hso-sync-token", decision)

if __name__ == "__main__":
    unittest.main()
