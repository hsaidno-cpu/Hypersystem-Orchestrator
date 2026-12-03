"""Unit tests for central catalog and instruction vault invariants."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class CatalogValidationTests(unittest.TestCase):
    def test_catalog_validator_passes(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "tools" / "validate_catalog.py")],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
        catalog = json.loads((ROOT / "catalog" / "plugins.json").read_text(encoding="utf-8"))
        snapshots = json.loads((ROOT / "catalog" / "instruction-snapshots.json").read_text(encoding="utf-8"))
        self.assertIn(f"PASS: {len(catalog['plugins'])} unique plugin identities", result.stdout)
        self.assertIn("PASS: 5 declared and pinned source submodules", result.stdout)
        self.assertIn(f"PASS: {snapshots['total_skill_records']} indexed skill instruction records", result.stdout)

    def test_private_submodule_is_declared(self):
        gitmodules = (ROOT / ".gitmodules").read_text(encoding="utf-8")
        self.assertIn("anatomi-prompt-strategis", gitmodules)
        self.assertIn("https://github.com/hsaidno-cpu/anatomi-prompt-strategis.git", gitmodules)

    def test_legacy_plugin_is_redirect_only(self):
        catalog = json.loads((ROOT / "catalog" / "plugins.json").read_text(encoding="utf-8"))
        legacy = next(p for p in catalog["plugins"] if p["plugin_key"] == "asfree-legacy")
        self.assertEqual(legacy["source_state"], "canonical_redirect")
        self.assertEqual(legacy["alias_of"], "asfree-canonical")
        self.assertEqual(legacy["source_classification"], "LEGACY_REDIRECT")

    def test_adjacent_domains_have_separate_owners(self):
        catalog = json.loads((ROOT / "catalog" / "plugins.json").read_text(encoding="utf-8"))
        by_key = {p["plugin_key"]: p for p in catalog["plugins"]}
        self.assertIn("general analytical", by_key["skill-analyzer"]["purpose"].lower())
        self.assertIn("technical anatomy", by_key["asfree-canonical"]["purpose"].lower())
        self.assertIn("independent", by_key["evaluator-team"]["purpose"].lower())
        self.assertIn("engineering lifecycle", by_key["skill-developer-orchestrator"]["purpose"].lower())

    def test_video_explainer_deployment_and_source_versions_are_separate(self):
        catalog = json.loads((ROOT / "catalog" / "plugins.json").read_text(encoding="utf-8"))
        item = next(p for p in catalog["plugins"] if p["plugin_key"] == "video-explainer-promkes-v4-1-12")
        self.assertEqual(item["release_version"], "4.1.12")
        self.assertEqual(item["target_version"], "4.1.12")
        self.assertEqual(item["deployed_plugin_version"], "4.1.12")
        self.assertEqual(item["source_repository_version"], "4.1.9")
        self.assertEqual(item["observed_skill_version"], "v4.0.9")
        self.assertEqual(item["version_reconciliation_status"], "DEPLOYED_RELEASE_VERIFIED_SOURCE_BEHIND")
        self.assertEqual(item["source_classification"], "OFFICIAL_PUBLIC_SOURCE_LAGGING")



    def test_package_version_planes_are_recorded_without_collapsing_source_and_deployment(self):
        catalog = json.loads((ROOT / "catalog" / "plugins.json").read_text(encoding="utf-8"))
        repositories = json.loads((ROOT / "catalog" / "repositories.json").read_text(encoding="utf-8"))
        by_key = {p["plugin_key"]: p for p in catalog["plugins"]}
        for item in catalog["plugins"]:
            self.assertTrue(item["platform_package_version"])
            self.assertTrue(item["platform_current_release_id"])
            self.assertEqual(item["platform_scope"], "USER")
            self.assertEqual(item["platform_discoverability"], "PRIVATE")
        self.assertEqual(by_key["skill-analyzer"]["repository_version"], "1.3.0")
        self.assertEqual(by_key["skill-analyzer"]["platform_package_version"], "1.0.0")
        self.assertEqual(by_key["asfree-canonical"]["repository_version"], "0.5.0-rc.2")
        self.assertEqual(by_key["asfree-canonical"]["platform_package_version"], "0.5.0-rc.2")
        self.assertEqual(by_key["asfree-canonical"]["instruction_skill_count"], 15)
        asfree_source = next(r for r in repositories["repositories"] if r["repository_id"] == "asfree")
        self.assertEqual(asfree_source["pinned_commit"], "f814cff8e800136a6e3a1f664b41085076f19ac8")
        self.assertEqual(asfree_source["package_version"], "0.5.0-rc.2")
        self.assertEqual(by_key["video-explainer-promkes-v4-1-12"]["repository_version"], "4.1.9")
        self.assertEqual(by_key["video-explainer-promkes-v4-1-12"]["platform_package_version"], "4.1.12")
        self.assertEqual(by_key["anatomi-prompt-v3-octa-prompt"]["repository_version"], "3.0.0")
        self.assertEqual(by_key["anatomi-prompt-v3-octa-prompt"]["platform_package_version"], "3.0.0")

    def test_primary_responsibility_boundaries_are_distinct(self):
        catalog = json.loads((ROOT / "catalog" / "plugins.json").read_text(encoding="utf-8"))
        by_key = {p["plugin_key"]: p for p in catalog["plugins"]}
        self.assertIn("general analytical methodology", by_key["skill-analyzer"]["purpose"].lower())
        self.assertIn("technical anatomy", by_key["asfree-canonical"]["purpose"].lower())
        self.assertIn("independent", by_key["evaluator-team"]["purpose"].lower())
        self.assertIn("engineering lifecycle", by_key["skill-developer-orchestrator"]["purpose"].lower())
        self.assertIn("octa-prompt", by_key["anatomi-prompt-v3-octa-prompt"]["purpose"].lower())
        self.assertIn("source-content-to-prompt", by_key["ai-prompt-finder-creator"]["purpose"].lower())
        self.assertIn("general", by_key["photo-fixer"]["purpose"].lower())
        self.assertIn("restoration", by_key["master-photo-restoration"]["purpose"].lower())

    def test_media_plugin_owners_are_separated(self):
        catalog = json.loads((ROOT / "catalog" / "plugins.json").read_text(encoding="utf-8"))
        by_key = {p["plugin_key"]: p for p in catalog["plugins"]}
        self.assertIn("audio/voice-over-first", by_key["godex-motion-audio"]["purpose"].lower())
        self.assertIn("visual-first", by_key["motion-graphic-arifanara-v-01"]["purpose"].lower())
        self.assertIn("health", by_key["pvee-promkes-super-orchestrator"]["primary_domain"])
        self.assertIn("renderer-neutral production engine", by_key["video-explainer-promkes-v4-1-12"]["purpose"].lower())

    def test_photo_restoration_and_legacy_route_are_exclusive(self):
        catalog = json.loads((ROOT / "catalog" / "plugins.json").read_text(encoding="utf-8"))
        by_key = {p["plugin_key"]: p for p in catalog["plugins"]}
        fixer_negative = " ".join(by_key["photo-fixer"]["negative_triggers"]).lower()
        restoration_positive = " ".join(by_key["master-photo-restoration"]["primary_triggers"]).lower()
        self.assertIn("historical", fixer_negative)
        self.assertIn("aged", restoration_positive)
        self.assertEqual(by_key["asfree-legacy"]["source_classification"], "LEGACY_REDIRECT")
        self.assertEqual(by_key["asfree-legacy"]["alias_of"], "asfree-canonical")


    def test_compatibility_matrix_has_unique_edges_and_no_runtime_overclaim(self):
        catalog = json.loads((ROOT / "catalog" / "plugins.json").read_text(encoding="utf-8"))
        matrix = json.loads((ROOT / "catalog" / "compatibility-matrix.json").read_text(encoding="utf-8"))
        keys = {p["plugin_key"] for p in catalog["plugins"]}
        edges = matrix["integrations"]
        ids = [e["integration_id"] for e in edges]
        self.assertEqual(len(edges), matrix["integration_count"])
        self.assertEqual(len(ids), len(set(ids)))
        for edge in edges:
            self.assertIn(edge["producer_plugin"], keys)
            self.assertIn(edge["consumer_plugin"], keys)
            self.assertIn(edge["canonical_truth_owner"], keys)
            self.assertTrue(edge["input_artifacts"])
            self.assertTrue(edge["output_artifact"])
            self.assertEqual(edge["contract_version"], "1.0.0")
            # The catalog is authoritative for the evidence stage. All current
            # edges, including Ponytail -> SDO, have passing schema and behavior
            # contract tests. Host activation and real runtime execution remain
            # untested, so CONTRACT_TESTED must never be promoted beyond that.
            self.assertEqual(edge["status"], "CONTRACT_TESTED")
            self.assertEqual(edge["schema_contract_test"], "PASS")
            self.assertEqual(edge["contract_behavior_test"], "PASS")
            self.assertEqual(edge["runtime_execution_test"], "NOT_RUN")
            self.assertEqual(edge["host_activation_test"], "NOT_RUN")
        by_id = {e["integration_id"]: e for e in edges}
        self.assertEqual(by_id["INT-PVEE-VIDEO-001"]["canonical_truth_owner"], "pvee-promkes-super-orchestrator")
        self.assertEqual(by_id["INT-EVALUATOR-SDO-001"]["consumer_plugin"], "skill-developer-orchestrator")
        self.assertEqual(by_id["INT-PHOTO-RESTORE-ROUTE-001"]["handoff_type"], "ROUTING_OVERRIDE")
        self.assertEqual(by_id["INT-GODEX-MOTION-001"]["canonical_truth_owner"], "godex-motion-audio")
        self.assertEqual(by_id["INT-PONYTAIL-SDO-001"]["canonical_truth_owner"], "skill-developer-orchestrator")


    def test_sdo_official_source_submodule_and_version_are_reconciled(self):
        catalog = json.loads((ROOT / "catalog" / "plugins.json").read_text(encoding="utf-8"))
        repositories = json.loads((ROOT / "catalog" / "repositories.json").read_text(encoding="utf-8"))
        sdo = next(p for p in catalog["plugins"] if p["plugin_key"] == "skill-developer-orchestrator")
        source = next(r for r in repositories["repositories"] if r["repository_id"] == "skill-developer-orchestrator")
        self.assertEqual(sdo["source_state"], "integrated_submodule")
        self.assertEqual(sdo["source_classification"], "OFFICIAL_SUBMODULE")
        self.assertEqual(sdo["release_version"], "0.1.0")
        self.assertEqual(sdo["repository_version"], "0.1.0")
        self.assertEqual(sdo["platform_package_version"], "0.1.0")
        self.assertEqual(sdo["version_alignment_state"], "SOURCE_AND_PLATFORM_MATCH")
        self.assertEqual(source["pinned_commit"], "9d3c4bc09179ff857df4f3819be83e1847571add")
        self.assertEqual(source["license_status"], "APACHE-2.0")
        self.assertTrue(source["commit_signature_verified"])

    def test_pvee_repository_is_candidate_not_canonical_submodule(self):
        catalog = json.loads((ROOT / "catalog" / "plugins.json").read_text(encoding="utf-8"))
        repositories = json.loads((ROOT / "catalog" / "repositories.json").read_text(encoding="utf-8"))
        pvee = next(p for p in catalog["plugins"] if p["plugin_key"] == "pvee-promkes-super-orchestrator")
        source = next(r for r in repositories["repositories"] if r["repository_id"] == "pvee-promkes-candidate")
        self.assertEqual(pvee["source_state"], "candidate_repository")
        self.assertEqual(pvee["source_classification"], "CANDIDATE_INCOMPLETE")
        self.assertEqual(source["status"], "candidate_not_integrated")
        self.assertNotIn("submodule_path", source)
        self.assertIsNone(pvee["repository_version"])

    def test_sdo_version_match_does_not_hide_instruction_content_drift(self):
        catalog = json.loads((ROOT / "catalog" / "plugins.json").read_text(encoding="utf-8"))
        sdo = next(p for p in catalog["plugins"] if p["plugin_key"] == "skill-developer-orchestrator")
        self.assertEqual(sdo["repository_version"], "0.1.0")
        self.assertEqual(sdo["platform_package_version"], "0.1.0")
        self.assertEqual(sdo["version_alignment_state"], "SOURCE_AND_PLATFORM_MATCH")
        self.assertEqual(sdo["source_instruction_parity_status"], "DRIFT_DETECTED")
        self.assertEqual(sdo["source_sync_status"], "SOURCE_INSTRUCTION_DRIFT_DETECTED")
        self.assertIn("23,651", sdo["source_instruction_parity_note"])
        self.assertIn("10,573", sdo["source_instruction_parity_note"])
    def test_people_business_competency_academy_is_snapshot_only_and_scoped(self):
        catalog = json.loads((ROOT / "catalog" / "plugins.json").read_text(encoding="utf-8"))
        item = next(p for p in catalog["plugins"] if p["plugin_key"] == "people-business-competency-academy")
        self.assertEqual(item["plugin_creator_id"], "plugins_6b039ef9d14c81918f521f6fe56a8ddc")
        self.assertEqual(item["source_state"], "pending_repository")
        self.assertIsNone(item["source_repository_id"])
        self.assertEqual(item["source_classification"], "NOT_IDENTIFIED")
        self.assertEqual(item["instruction_skill_count"], 9)
        self.assertEqual(item["platform_package_version"], "0.1.0")
        self.assertEqual(item["source_sync_status"], "GITHUB_SOURCE_NOT_IDENTIFIED")

        snapshot = json.loads((ROOT / "catalog" / "instruction-snapshots.json").read_text(encoding="utf-8"))
        indexed = next(p for p in snapshot["plugins"] if p["plugin_key"] == "people-business-competency-academy")
        self.assertEqual(indexed["skill_count"], 9)
        self.assertEqual(indexed["plugin_creator_release_id"], "pluginrel_6b039efc6dfc81919fffbe265e8f84c9")

        book_catalog = json.loads((ROOT / "plugin-instructions" / "people-business-competency-academy" / "assets" / "competency-and-reading-catalog.json").read_text(encoding="utf-8"))
        self.assertEqual(book_catalog["totals"]["competencies"], 20)
        self.assertEqual(book_catalog["totals"]["people_skills_competencies"], 12)
        self.assertEqual(book_catalog["totals"]["business_skills_competencies"], 8)
        self.assertEqual(book_catalog["totals"]["book_references"], 100)
        self.assertEqual(sum(len(d["books"]) for d in book_catalog["domains"]), 100)
        self.assertTrue(all(b["bibliographic_verification"] == "NOT_INDEPENDENTLY_VERIFIED" for d in book_catalog["domains"] for b in d["books"]))

    def test_pre_registration_is_additive_and_snapshot_only(self):
        catalog = json.loads((ROOT / "catalog" / "plugins.json").read_text(encoding="utf-8"))
        snapshots = json.loads((ROOT / "catalog" / "instruction-snapshots.json").read_text(encoding="utf-8"))
        pre = next(p for p in catalog["plugins"] if p["plugin_key"] == "progressive-roadmap-evaluator")
        indexed = next(p for p in snapshots["plugins"] if p["plugin_key"] == "progressive-roadmap-evaluator")
        self.assertEqual(catalog["expected_plugin_count"], len(catalog["plugins"]))
        self.assertEqual(pre["plugin_creator_id"], "plugins_6b038580bc488191ac56d9e586071bfc")
        self.assertEqual(pre["platform_package_version"], "0.1.6")
        self.assertEqual(pre["repository_version"], "0.1.6")
        self.assertEqual(pre["source_sync_status"], "SOURCE_PACKAGE_PARITY_VERIFIED")
        self.assertEqual(pre["platform_current_release_id"], "pluginrel_6b0961f9dca08191a8af34dbb2e02881")
        self.assertEqual(pre["source_state"], "private_repository_source")
        self.assertEqual(pre["source_repository_id"], "pre-rpeds-shared-roadmap-dna")
        self.assertEqual(pre["current_installed_skill_count"], 14)
        self.assertEqual(pre["deployed_plugin_version"], "0.1.6")
        self.assertEqual(pre["plugin_creator_current_release_id"], "pluginrel_6b0961f9dca08191a8af34dbb2e02881")
        self.assertEqual(pre["instruction_skill_count"], 9)
        self.assertEqual(indexed["skill_count"], 9)
        self.assertEqual(indexed["package_version"], "0.1.1")
        self.assertEqual(indexed["latest_observed_package_version"], "0.1.6")
        self.assertEqual(indexed["latest_observed_release_id"], "pluginrel_6b0961f9dca08191a8af34dbb2e02881")
        self.assertEqual(indexed["snapshot_freshness"], "STALE_HISTORICAL_SNAPSHOT")
        self.assertEqual(
            snapshots["total_skill_records"],
            sum(item.get("skill_count", 0) for item in snapshots["plugins"]),
        )


    def test_executive_workday_orchestrator_is_private_and_pointer_only(self):
        catalog = json.loads((ROOT / "catalog" / "plugins.json").read_text(encoding="utf-8"))
        snapshots = json.loads((ROOT / "catalog" / "instruction-snapshots.json").read_text(encoding="utf-8"))
        item = next(p for p in catalog["plugins"] if p["plugin_key"] == "executive-workday-orchestrator")
        self.assertEqual(item["plugin_creator_id"], "plugins_6b073a60088081918a8958ab761cb505")
        self.assertEqual(item["source_state"], "pending_repository")
        self.assertIsNone(item["source_repository_id"])
        self.assertEqual(item["instruction_skill_count"], 14)
        self.assertEqual(item["platform_package_version"], "0.1.0")
        self.assertEqual(item["platform_scope"], "USER")
        self.assertEqual(item["platform_discoverability"], "PRIVATE")
        self.assertEqual(item["source_sync_status"], "GITHUB_SOURCE_NOT_IDENTIFIED")
        self.assertEqual(item["version_reconciliation_status"], "NOT_VERIFIED")

        indexed = next(p for p in snapshots["plugins"] if p["plugin_key"] == "executive-workday-orchestrator")
        self.assertEqual(indexed["skill_count"], 14)
        self.assertEqual(indexed["plugin_creator_release_id"], "pluginrel_6b073a6285d481918d11cdbf1bb7643f")
        self.assertEqual(indexed["public_mirror_status"], "POINTER_AND_METADATA_ONLY")

    def test_ponytail_is_private_method_specialist_not_canonical_source(self):
        catalog = json.loads((ROOT / "catalog" / "plugins.json").read_text(encoding="utf-8"))
        item = next(p for p in catalog["plugins"] if p["plugin_key"] == "ponytail-engineering-optimizer")
        self.assertEqual(item["plugin_creator_id"], "plugins_6b044f34a5a481919ffc95eadee4383b")
        self.assertEqual(item["source_state"], "pending_repository")
        self.assertIsNone(item["source_repository_id"])
        self.assertEqual(item["source_classification"], "NOT_IDENTIFIED")
        self.assertEqual(item["platform_package_version"], "0.1.0")
        self.assertEqual(item["platform_current_release_id"], "pluginrel_6b044f37640081918df7f449298d72cf")
        self.assertEqual(item["platform_scope"], "USER")
        self.assertEqual(item["platform_discoverability"], "PRIVATE")
        self.assertEqual(item["instruction_skill_count"], 9)
        pointer = ROOT / item["instruction_snapshot_path"]
        self.assertTrue(pointer.is_file())
        self.assertIn("not mirrored", pointer.read_text(encoding="utf-8").lower())


    def test_vibe_coding_mentor_uses_verified_private_source(self):
        catalog = json.loads((ROOT / "catalog" / "plugins.json").read_text(encoding="utf-8"))
        snapshots = json.loads((ROOT / "catalog" / "instruction-snapshots.json").read_text(encoding="utf-8"))
        repositories = json.loads((ROOT / "catalog" / "repositories.json").read_text(encoding="utf-8"))
        item = next(p for p in catalog["plugins"] if p["plugin_key"] == "vibe-coding-mentor")
        source = next(r for r in repositories["repositories"] if r["repository_id"] == "vibe-coding-mentor")
        indexed = next(p for p in snapshots["plugins"] if p["plugin_key"] == "vibe-coding-mentor")
        self.assertEqual(catalog["expected_plugin_count"], len(catalog["plugins"]))
        self.assertEqual(item["source_state"], "private_repository_source")
        self.assertEqual(item["source_repository_id"], "vibe-coding-mentor")
        self.assertEqual(item["source_classification"], "OFFICIAL_PRIVATE_REPOSITORY_LICENSE_UNASSESSED")
        self.assertEqual(item["instruction_source_authority"], "CANONICAL_REPOSITORY_SOURCE")
        self.assertEqual(item["repository_version"], "0.1.0")
        self.assertEqual(item["platform_package_version"], "0.1.0")
        self.assertEqual(item["version_alignment_state"], "SOURCE_AND_PLATFORM_MATCH")
        self.assertEqual(item["version_reconciliation_status"], "SOURCE_VERIFIED_IN_SYNC")
        self.assertEqual(item["source_instruction_parity_status"], "MATCH")
        self.assertEqual(item["source_sync_status"], "SOURCE_PACKAGE_PARITY_VERIFIED")
        self.assertEqual(item["instruction_skill_count"], 10)
        self.assertEqual(source["visibility"], "private")
        self.assertEqual(source["status"], "private_source_verified")
        self.assertEqual(source["pinned_commit"], "84214752bb298002b96f9ff1c60e16b7a09e99d7")
        self.assertEqual(source["package_file_count"], 18)
        self.assertEqual(source["package_parity_status"], "MATCH")
        self.assertEqual(source["license_status"], "NOT_ASSESSED")
        self.assertEqual(indexed["skill_count"], 10)
        self.assertEqual(indexed["source_commit"], source["pinned_commit"])
        self.assertEqual(
            snapshots["total_skill_records"],
            sum(plugin["instruction_skill_count"] for plugin in catalog["plugins"]),
        )
        self.assertTrue((ROOT / item["instruction_snapshot_path"]).is_file())

    def test_hyper_orchestrator_is_subordinate_private_pointer_only(self):
        catalog = json.loads((ROOT / "catalog" / "plugins.json").read_text(encoding="utf-8"))
        snapshots = json.loads((ROOT / "catalog" / "instruction-snapshots.json").read_text(encoding="utf-8"))
        distribution = json.loads((ROOT / "catalog" / "distribution-registry.json").read_text(encoding="utf-8"))
        item = next(plugin for plugin in catalog["plugins"] if plugin["plugin_key"] == "hyper-orchestrator")
        indexed = next(plugin for plugin in snapshots["plugins"] if plugin["plugin_key"] == "hyper-orchestrator")
        distributed = next(plugin for plugin in distribution["plugins"] if plugin["plugin_key"] == "hyper-orchestrator")

        self.assertEqual(item["plugin_creator_id"], "plugins_6b10e9ce438c8191a12adcb7f25c20a6")
        self.assertEqual(item["release_version"], "0.1.0")
        self.assertEqual(item["platform_scope"], "USER")
        self.assertEqual(item["platform_discoverability"], "PRIVATE")
        self.assertEqual(item["source_state"], "pending_repository")
        self.assertEqual(item["source_classification"], "NOT_IDENTIFIED")
        self.assertEqual(item["instruction_skill_count"], 6)
        self.assertEqual(item["source_instruction_parity_status"], "NOT_COMPARED")
        self.assertIn("HSAR retains forensic case ownership", item["responsibility_owner"])
        self.assertIn("Does not outrank, replace or modify HSAR", item["boundary"])

        pointer = ROOT / item["instruction_snapshot_path"]
        self.assertTrue(pointer.is_file())
        self.assertIn("private skill bodies", pointer.read_text(encoding="utf-8").lower())
        self.assertEqual(indexed["plugin_creator_release_id"], "pluginrel_6b10e9d1908481918a1d90a0e7c11c99")
        self.assertEqual(indexed["skill_count"], 6)
        self.assertEqual(distributed["distribution_status"], "snapshot_only")
        self.assertEqual(distributed["platform_package_version"], "0.1.0")
        self.assertIsNone(distributed["package_artifact"])
        self.assertIn("PRIVATE_PLUGIN_CREATOR_USER_SCOPE_NOT_PUBLICLY_DISTRIBUTABLE", distributed["blockers"])
        self.assertEqual(distribution["plugin_count"], len(distribution["plugins"]))


    def test_logo_analyzer_is_private_pointer_only(self):
        catalog = json.loads((ROOT / "catalog" / "plugins.json").read_text(encoding="utf-8"))
        snapshots = json.loads((ROOT / "catalog" / "instruction-snapshots.json").read_text(encoding="utf-8"))
        distribution = json.loads((ROOT / "catalog" / "distribution-registry.json").read_text(encoding="utf-8"))
        routing = json.loads((ROOT / "catalog" / "hso-routing-policy.json").read_text(encoding="utf-8"))
        capabilities = json.loads((ROOT / "catalog" / "hso-runtime-capabilities.json").read_text(encoding="utf-8"))

        item = next(plugin for plugin in catalog["plugins"] if plugin["plugin_key"] == "logo-analyzer")
        indexed = next(plugin for plugin in snapshots["plugins"] if plugin["plugin_key"] == "logo-analyzer")
        distributed = next(plugin for plugin in distribution["plugins"] if plugin["plugin_key"] == "logo-analyzer")
        route = routing["task_types"]["plugin.logo_analysis"]

        self.assertEqual(item["plugin_creator_id"], "plugins_6b10f92461e881919ec0336fb2a267a4")
        self.assertEqual(item["release_version"], "0.1.1")
        self.assertEqual(item["platform_current_release_id"], "pluginrel_6b110156330c81918301a916a6c0ed16")
        self.assertEqual(item["platform_package_version"], "0.1.1")
        self.assertIsNone(item["source_repository_id"])
        self.assertEqual(item["version_alignment_state"], "PLATFORM_ONLY_SOURCE_NOT_IDENTIFIED")
        self.assertEqual(item["platform_scope"], "USER")
        self.assertEqual(item["platform_discoverability"], "PRIVATE")
        self.assertEqual(item["source_state"], "pending_repository")
        self.assertEqual(item["source_classification"], "NOT_IDENTIFIED")
        self.assertEqual(item["instruction_skill_count"], 7)
        self.assertEqual(item["source_instruction_parity_status"], "NOT_COMPARED")
        self.assertEqual(indexed["skill_count"], 7)
        self.assertEqual(indexed["plugin_creator_release_id"], item["platform_current_release_id"])
        self.assertEqual(indexed["package_version"], "0.1.1")
        self.assertEqual(indexed["public_mirror_status"], "POINTER_AND_METADATA_ONLY")
        self.assertEqual(distributed["distribution_status"], "snapshot_only")
        self.assertIsNone(distributed["package_artifact"])
        self.assertIn("PRIVATE_PLUGIN_CREATOR_USER_SCOPE_NOT_PUBLICLY_DISTRIBUTABLE", distributed["blockers"])
        self.assertIn("reverse-engineer", " ".join(item["primary_triggers"]).lower())
        self.assertIn("reconstruction", item["purpose"].lower())
        self.assertEqual(route["primary_owner"], "logo-analyzer")
        self.assertEqual(route["action_id"], "plugin.skill.invoke.logo-analyzer")
        registered = {entry["capability_id"] for entry in capabilities["capabilities"]}
        self.assertNotIn(route["action_id"], registered)
        self.assertEqual(catalog["expected_plugin_count"], len(catalog["plugins"]))
        self.assertEqual(distribution["plugin_count"], len(distribution["plugins"]))
        self.assertEqual(
            snapshots["total_skill_records"],
            sum(plugin.get("skill_count", 0) for plugin in snapshots["plugins"]),
        )

if __name__ == "__main__":
    unittest.main()


    def test_pre_rpeds_federation_registry_preserves_peer_manifestations(self):
        registry = json.loads((ROOT / 'catalog' / 'pre-rpeds-federation.json').read_text(encoding='utf-8'))
        self.assertEqual(registry['canonical_identity'], 'pre-rpeds-shared-roadmap-dna')
        manifestations = {item['manifestation_id']: item for item in registry['manifestations']}
        self.assertIn('pre-standalone', manifestations)
        self.assertIn('asfree-rpeds', manifestations)
        self.assertEqual(manifestations['pre-standalone']['kind'], 'FIRST_CLASS_MANIFESTATION')
        self.assertEqual(manifestations['asfree-rpeds']['kind'], 'FIRST_CLASS_MANIFESTATION')
        self.assertEqual(len(manifestations['asfree-rpeds']['retained_modules']), 4)
        self.assertFalse(registry['adoption_policy']['default_auto_adopt_nonbreaking'])
        self.assertEqual(registry['readiness']['status'], 'PARTIALLY_DEPLOYED')
        self.assertEqual(registry['readiness']['release_event_test'], 'NOT_RUN')
        self.assertEqual(registry['readiness']['edge_function_version'], 5)
        self.assertEqual(registry['readiness']['reconciliation_endpoint'], 'DEPLOYED')
        self.assertFalse(registry['readiness']['runtime_verified'])
