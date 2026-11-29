import unittest
from dataclasses import asdict
from hashlib import sha256
from energy_policy_llm.legal_chunker import chunk_legal_text
from energy_policy_llm.llm_experiment_protocol import PolicyQuery,EvidenceSelection,prepare_prompt
from energy_policy_llm.provider_policy_adapter import provider_draft_to_unverified_ir
from energy_policy_llm.compiler_v2 import compile_policy
from energy_policy_llm.model_profile import synthetic_profile

LAW="""17.9.571.8 RENEWABLE TARGET:
        C. A distribution cooperative must ensure that by 2030 fifty percent of retail sales are renewable.
"""

class ProviderToIRTests(unittest.TestCase):
    def setUp(self):
        self.chunks=chunk_legal_text(LAW,"SYN")
        digest=sha256(LAW.encode("utf-8")).hexdigest()
        evidence=tuple(EvidenceSelection(c.chunk_id,c.source_id,c.source_sha256,
                     c.start_char,c.end_char,c.exact_text) for c in self.chunks)
        self.prompt=prepare_prompt(PolicyQuery("SYN-CLAIM","SYN",digest,
                         "What share is required?"),"STRUCTURE_AWARE",evidence,
                         source_text=LAW)
        parent=self.chunks[0]
        sub=self.chunks[1]
        def cite(phrase,c):
            p=LAW.index(phrase,c.start_char,c.end_char)
            return {"chunk_id":c.chunk_id,"start_char":p,
                    "end_char":p+len(phrase),"exact_text":phrase}
        self.fields={
            "provision":"17.9.571.8",
            "legal_type":"TARGET",
            "metric":"ELIGIBLE_RENEWABLE_RETAIL_SALES",
            "entity_id":"distribution_cooperative",
            "year":2030,"target_fraction":.5}
        self.refs={"provision":[cite("17.9.571.8",parent)],
                   "legal_type":[cite("must",sub)],
                   "metric":[cite("retail sales",sub)],
                   "entity_id":[cite("distribution cooperative",sub)],
                   "year":[cite("2030",sub)],
                   "target_fraction":[cite("fifty percent",sub)]}
    def prediction(self):
        return {"status":"DRAFT","fields":self.fields,
                "per_field_evidence":self.refs}
    def test_quote_matched_draft_stays_unverified_and_compiler_abstains(self):
        out=provider_draft_to_unverified_ir(self.prompt,self.prediction(),
                                            LAW,self.chunks)
        self.assertEqual(out.status,"UNVERIFIED_POLICY_IR_AI_DRAFT")
        self.assertFalse(out.human_gold)
        self.assertFalse(out.compiler_eligible)
        ir=out.bridge.policy_ir
        self.assertFalse(ir.evidence_verified)
        self.assertFalse(ir.human_adjudicated)
        self.assertEqual(compile_policy(ir,synthetic_profile(full=True)).status,"ABSTAIN")

    def test_true_quote_but_wrong_entity_semantics_abstains(self):
        sub=self.chunks[1]
        st=LAW.index("2030")
        self.refs["entity_id"]=[{"chunk_id":sub.chunk_id,"start_char":st,
                 "end_char":st+4,"exact_text":"2030"}]
        out=provider_draft_to_unverified_ir(self.prompt,self.prediction(),
                                            LAW,self.chunks)
        self.assertEqual(out.status,"ABSTAIN")
        self.assertIn("ENTITY_SUPPORT_NOT_VISIBLE",str(out.reasons))

    def test_incorrect_source_or_missing_evidence_abstains(self):
        out=provider_draft_to_unverified_ir(self.prompt,self.prediction(),
                                            LAW+"bad",self.chunks)
        self.assertEqual(out.status,"ABSTAIN")
        self.assertIn("SOURCE_DIGEST_MISMATCH",out.reasons)
        self.refs["target_fraction"]=[]
        self.assertEqual(provider_draft_to_unverified_ir(
            self.prompt,self.prediction(),LAW,self.chunks).status,"ABSTAIN")

    def test_suspicious_reference_forces_review(self):
        out=provider_draft_to_unverified_ir(self.prompt,self.prediction(),
                    LAW,self.chunks,source_ambiguities=("suspected crossref",))
        self.assertEqual(out.status,"ABSTAIN")
        self.assertIn("SOURCE_AMBIGUITY",out.reasons)
    def test_direct_cannot_fabricate_provenance(self):
        q=PolicyQuery("SYN-CLAIM","SYN",sha256(LAW.encode("utf-8")).hexdigest(),"Question")
        direct=prepare_prompt(q,"DIRECT")
        self.assertEqual(provider_draft_to_unverified_ir(
            direct,self.prediction(),LAW,self.chunks).status,"ABSTAIN")

if __name__=="__main__":
    unittest.main()
