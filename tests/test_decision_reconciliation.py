import json
import tempfile
import unittest
from pathlib import Path

from tools.reconcile_decision_registry import ReconciliationError, reconcile


class DecisionReconciliationTests(unittest.TestCase):
    def build_fixture(
        self,
        root: Path,
        index_status: str,
        *,
        include_adr_012: bool = False,
        register_adr_012: bool = True,
    ):
        hsmart = root / "hsmart"
        hso = root / "hso"
        (hsmart / "docs/architecture/adr").mkdir(parents=True)
        (hso / "docs/governance").mkdir(parents=True)
        (hso / "contracts").mkdir(parents=True)
        schema_source = Path(__file__).resolve().parents[1] / "contracts/decision-registry.schema.json"
        (hso / "contracts/decision-registry.schema.json").write_text(
            schema_source.read_text(encoding="utf-8"), encoding="utf-8"
        )

        (hsmart / "docs/architecture/DECISION-LOG.md").write_text(
            "| ADR | Decision | Status |\n"
            "|---|---|---|\n"
            "| ADR-001 | Modular monolith first; extract services by evidence | Accepted baseline |\n"
            f"| ADR-011 | MVP application stack and infrastructure direction | {index_status} |\n",
            encoding="utf-8",
        )
        (hsmart / "docs/architecture/adr/ADR-011-implementation-stack-and-infrastructure.md").write_text(
            "# ADR-011\n"
            "- **Status:** ACCEPTED BY GOV-01 — INTERNAL TECHNICAL BASELINE\n"
            "- **Version:** 1.2.0\n"
            "- **Date:** 2026-11-22\n"
            "- **Decision owner:** GOV-01 Project Sponsor / Accountable Owner\n"
            "Approval: HSMART-GOV-DEC-2026-11-22-002\n",
            encoding="utf-8",
        )
        if include_adr_012:
            index_path = hsmart / "docs/architecture/DECISION-LOG.md"
            with index_path.open("a", encoding="utf-8") as handle:
                handle.write(
                    "| ADR-012 | HSMART–HSO Smart Context Orchestrator Recovery Protocol (HSCORP) "
                    "| PROPOSED — pending GOV-01 acceptance; draft implementation only |\n"
                )

        registry = {
            "schema_version": "1.0.0",
            "registry_id": "HSO-GOVERNANCE-DECISION-REGISTRY",
            "registry_version": "0.1.0",
            "purpose": "Test-only fixture for deterministic reconciliation tests.",
            "authority": {},
            "sources": {},
            "identifier_contract": {},
            "reconciliation_policy": {},
            "hsmart_architectural_decisions": [
                {
                    "adr_id": "ADR-001",
                    "title": "Modular monolith first; extract services by evidence",
                    "expected_status": "ACCEPTED",
                    "status_authority": "HSMART_DECISION_LOG_SUMMARY",
                    "source_path": "docs/architecture/DECISION-LOG.md",
                },
                {
                    "adr_id": "ADR-011",
                    "title": "MVP application stack and infrastructure direction",
                    "expected_status": "ACCEPTED",
                    "status_authority": "HSMART_ADR_DETAIL_AND_GOV01_APPROVAL_RECORD",
                    "source_path": "docs/architecture/adr/ADR-011-implementation-stack-and-infrastructure.md",
                    "source_version": "1.2.0",
                    "approval_record_id": "HSMART-GOV-DEC-2026-11-22-002",
                },
            ],
            "hso_governance_decisions": [
                {
                    "record_id": "HSO-DC-0001",
                    "title": "Test governance decision",
                    "decision_status": "ACCEPTED",
                    "decision_type": "Architecture",
                    "source_kind": "NOTION_DECISION_LOG_SNAPSHOT",
                    "notion_page_url": "https://example.org/decision/1",
                    "rationale_summary": "Test",
                }
            ],
        }
        if include_adr_012 and register_adr_012:
            registry["hsmart_architectural_decisions"].append(
                {
                    "adr_id": "ADR-012",
                    "title": "HSMART–HSO Smart Context Orchestrator Recovery Protocol (HSCORP)",
                    "expected_status": "PROPOSED",
                    "status_authority": "HSMART_DECISION_LOG_SUMMARY",
                    "source_path": "docs/architecture/DECISION-LOG.md",
                    "source_version": "SUMMARY_ONLY",
                }
            )
        (hso / "docs/governance/decision-registry.json").write_text(
            json.dumps(registry), encoding="utf-8"
        )
        return hsmart, hso

    def test_accepted_detail_and_pending_index_is_drift(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            hsmart, hso = self.build_fixture(
                root, "Recommended baseline; formal acceptance pending"
            )
            report = reconcile(
                hsmart, hso / "docs/governance/decision-registry.json", hso
            )
            self.assertEqual(report["reconciliation_status"], "DRIFT")
            self.assertTrue(
                any(
                    x["record_id"] == "ADR-011" and x["field"] == "status"
                    for x in report["findings"]
                )
            )

    def test_aligned_index_and_detail_match(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            hsmart, hso = self.build_fixture(
                root, "Accepted by GOV-01 — internal KM1 technical baseline"
            )
            report = reconcile(
                hsmart, hso / "docs/governance/decision-registry.json", hso
            )
            self.assertEqual(report["reconciliation_status"], "MATCH")
            self.assertEqual(report["summary"]["error_count"], 0)

    def test_missing_detailed_adr_fails_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            hsmart, hso = self.build_fixture(
                root, "Accepted by GOV-01 — internal KM1 technical baseline"
            )
            (
                hsmart
                / "docs/architecture/adr/ADR-011-implementation-stack-and-infrastructure.md"
            ).unlink()
            with self.assertRaises(ReconciliationError):
                reconcile(
                    hsmart, hso / "docs/governance/decision-registry.json", hso
                )

    def test_proposed_hsmart_adr_is_reconciled_without_acceptance_promotion(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            hsmart, hso = self.build_fixture(
                root,
                "Accepted by GOV-01 — internal KM1 technical baseline",
                include_adr_012=True,
            )
            report = reconcile(
                hsmart, hso / "docs/governance/decision-registry.json", hso
            )
            self.assertEqual(report["reconciliation_status"], "MATCH")
            registry = json.loads(
                (hso / "docs/governance/decision-registry.json").read_text(encoding="utf-8")
            )
            adr012 = next(
                item for item in registry["hsmart_architectural_decisions"]
                if item["adr_id"] == "ADR-012"
            )
            self.assertEqual(adr012["expected_status"], "PROPOSED")

    def test_proposed_hsmart_adr_missing_from_registry_fails_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            hsmart, hso = self.build_fixture(
                root,
                "Accepted by GOV-01 — internal KM1 technical baseline",
                include_adr_012=True,
                register_adr_012=False,
            )
            report = reconcile(
                hsmart, hso / "docs/governance/decision-registry.json", hso
            )
            self.assertEqual(report["reconciliation_status"], "MISSING_SOURCE")
            self.assertTrue(
                any(
                    item["record_id"] == "ADR-012"
                    and item["kind"] == "UNREGISTERED_SOURCE"
                    for item in report["findings"]
                )
            )

    def test_invalid_registry_schema_fails_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            hsmart, hso = self.build_fixture(
                root, "Accepted by GOV-01 — internal KM1 technical baseline"
            )
            registry_path = hso / "docs/governance/decision-registry.json"
            payload = json.loads(registry_path.read_text(encoding="utf-8"))
            payload["hsmart_architectural_decisions"][0].pop("status_authority")
            registry_path.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaises(ReconciliationError):
                reconcile(hsmart, registry_path, hso)


if __name__ == "__main__":
    unittest.main()
