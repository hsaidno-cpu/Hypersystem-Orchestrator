import unittest
from tools import hsar_som_resolver as som

def graph():
    return {
        "schema_version":"1.0.0","graph_revision":"fixture-1",
        "components":[
            {"component_id":"A","display_name":"Data Superhead","entity_type":"superhead","status":"active","availability":"available","reliability_score":0.99,"reliability_evidence_refs":["eval:A"],"domain_tags":["data"],"supported_roles":["research_lead"],"capabilities":[{"capability_id":"statistics","proficiency":5,"evidence_strength":0.99,"evidence_refs":["test:A"]}]},
            {"component_id":"B","display_name":"Engineering Superhead","entity_type":"superhead","status":"active","availability":"available","reliability_score":0.95,"reliability_evidence_refs":["eval:B"],"domain_tags":["engineering"],"supported_roles":["technical_lead"],"capabilities":[{"capability_id":"api_design","proficiency":5,"evidence_strength":0.95,"evidence_refs":["test:B"]}]},
            {"component_id":"C","display_name":"Specialist Skill","entity_type":"skill","status":"active","availability":"available","reliability_score":0.94,"reliability_evidence_refs":["eval:C"],"domain_tags":["data","engineering"],"supported_roles":["integrator"],"capabilities":[{"capability_id":"statistics","proficiency":5,"evidence_strength":0.96,"evidence_refs":["test:C"]},{"capability_id":"api_design","proficiency":4,"evidence_strength":0.9,"evidence_refs":["test:C2"]}]}
        ],
        "edges":[{"source_component_id":"A","target_component_id":"C","relation_type":"overlaps_with","capability_ids":["statistics"]}]
    }

def task(capability="statistics", domain="data", risk="low", priority="normal"):
    return {"task_id":"T-1","task_revision":"r1","context_revision":"ctx-1","scope_digest":"a"*64,
            "title":"Test task","priority":priority,"risk_level":risk,"complexity":2,
            "required_capabilities":[{"capability_id":capability,"weight":1.0,"min_proficiency":3}],
            "required_domains":[domain],"desired_roles":["integrator"],"governance_policy_ref":"GOV-REF-1"}

def handoff(previous, task_data):
    return {"previous_decision_id":previous["decision_id"],"task_scope_digest":task_data["scope_digest"],
            "context_revision":task_data["context_revision"],"transfer_reason":"Engineering phase requires API design",
            "completed_work_refs":["work:done"],"pending_work_refs":["work:pending"],"open_risk_refs":["risk:1"],
            "decision_refs":["decision:1"],"artifact_refs":["artifact:1"],"approval_state_refs":["approval:unchanged"]}

class HsarSomResolverTests(unittest.TestCase):
    def test_leadership_changes_with_task_domain(self):
        data=graph()
        self.assertEqual(som.resolve(data,task())["leadership"]["lead_coordinator"]["component_id"],"A")
        self.assertEqual(som.resolve(data,task("api_design","engineering"))["leadership"]["lead_coordinator"]["component_id"],"B")

    def test_all_entity_types_can_lead_when_best_fit(self):
        for kind in ("superhead","orchestrator","plugin","skill","subskill","agent","evaluator","engineering_component"):
            data=graph()
            data["components"][1]["entity_type"]=kind
            with self.subTest(entity_type=kind):
                out=som.resolve(data,task("api_design","engineering"))
                self.assertEqual(out["leadership"]["lead_coordinator"]["component_id"],"B")

    def test_skill_can_lead_on_stronger_evidence(self):
        data=graph(); data["components"][0]["capabilities"][0]["evidence_strength"]=.7
        self.assertEqual(som.resolve(data,task())["leadership"]["lead_coordinator"]["component_id"],"C")

    def test_overlap_triggers_collaboration(self):
        out=som.resolve(graph(),task())
        self.assertTrue(any(x["relationship"]=="overlaps_with" for x in out["collaboration_relationships"]))

    def test_complementarity_triggers_collaboration(self):
        both=task()
        both["required_capabilities"]=[
            {"capability_id":"statistics","weight":0.5,"min_proficiency":3},
            {"capability_id":"api_design","weight":0.5,"min_proficiency":3}]
        both["required_domains"]=["data","engineering"]
        out=som.resolve(graph(),both)
        self.assertTrue(any(x["relationship"]=="complements" for x in out["collaboration_relationships"]))

    def test_risk_changes_selection_weights(self):
        low=som.resolve(graph(),task())
        high=som.resolve(graph(),task(risk="critical",priority="critical"))
        self.assertGreater(high["selection_weights"]["evidence_strength"],low["selection_weights"]["evidence_strength"])

    def test_incomplete_handoff_is_rejected_before_transfer(self):
        previous=som.resolve(graph(),task())
        next_task=task("api_design","engineering")
        with self.assertRaises(som.SomError):
            som.resolve(graph(),next_task,previous,{"previous_decision_id":previous["decision_id"]})

    def test_scope_mismatched_handoff_blocks_transfer(self):
        previous=som.resolve(graph(),task())
        next_task=task("api_design","engineering")
        broken=handoff(previous,next_task); broken["task_scope_digest"]="b"*64
        out=som.resolve(graph(),next_task,previous,broken)
        self.assertEqual(out["decision_status"],"TRANSFER_BLOCKED_CONTEXT_GAP")
        self.assertEqual(out["leadership"]["lead_coordinator"]["component_id"],previous["leadership"]["lead_coordinator"]["component_id"])

    def test_complete_handoff_transfers_and_preserves_approval_refs(self):
        previous=som.resolve(graph(),task())
        next_task=task("api_design","engineering")
        out=som.resolve(graph(),next_task,previous,handoff(previous,next_task))
        self.assertEqual(out["leadership"]["transfer_state"],"TRANSFER_VERIFIED")
        self.assertEqual(out["leadership"]["lead_coordinator"]["component_id"],"B")
        self.assertIn("approval_state_refs",out["leadership"]["transfer_record"]["carried_forward"])

    def test_resolver_does_not_change_execution_or_governance(self):
        out=som.resolve(graph(),task())
        self.assertEqual(out["governance"]["execution_authorization"],"NOT_GRANTED")
        self.assertEqual(out["governance"]["approval_state"],"UNCHANGED")
        self.assertEqual(out["governance"]["permission_state"],"UNCHANGED")

    def test_multi_role_and_co_lead_assignment(self):
        data=task(); data["selection_policy"]={"co_lead_margin":1.0}
        data["desired_roles"]=["research_lead","integrator"]
        out=som.resolve(graph(),data)
        self.assertTrue(out["leadership"]["co_leads"])
        member=next(x for x in out["team_members"] if x["component_id"]=="A")
        self.assertIn("lead_orchestrator",member["assigned_roles"])
        self.assertIn("research_lead",member["assigned_roles"])

    def test_deterministic_replay(self):
        first=som.resolve(graph(),task())
        second=som.resolve(graph(),task())
        self.assertEqual(first["decision_id"],second["decision_id"])
        self.assertEqual(first,second)

    def test_unknown_graph_edge_is_rejected(self):
        data=graph(); data["edges"][0]["target_component_id"]="MISSING"
        with self.assertRaises(som.SomError):
            som.resolve(data,task())

if __name__ == "__main__":
    unittest.main()
