import unittest
from dataclasses import asdict
from hashlib import sha256
from energy_policy_llm.legal_chunker import chunk_legal_text
from energy_policy_llm.llm_experiment_protocol import PolicyQuery,EvidenceSelection,prepare_prompt
from energy_policy_llm.provider_evidence_gate import check_provider_grounding

LAW="""17.9.571.8 TARGET:
        C. Fifty percent of retail sales must be renewable by 2030.
17.9.571.9 EXTRA:
        A. Unrelated fifty percent local generation claim.
"""
class ProviderGroundingGateTests(unittest.TestCase):
    def setUp(self):
        self.chunks=chunk_legal_text(LAW,"SYN")
        c=next(x for x in self.chunks if x.subsection=="C")
        self.c=c
        digest=sha256(LAW.encode("utf-8")).hexdigest()
        self.prompt=prepare_prompt(PolicyQuery("q","SYN",digest,"What target applies?"),
            "BM25",(EvidenceSelection(c.chunk_id,c.source_id,c.source_sha256,
                                      c.start_char,c.end_char,c.exact_text),),
            source_text=LAW)
        st=LAW.index("Fifty percent")
        self.cite={"chunk_id":c.chunk_id,"start_char":st,
                   "end_char":st+len("Fifty percent"),"exact_text":"Fifty percent"}
    def test_quoted_field_matches_and_never_establishes_gold(self):
        out=check_provider_grounding(self.prompt,{"status":"DRAFT",
             "fields":{"target_fraction":0.5},
             "per_field_evidence":{"target_fraction":[self.cite]}},LAW,self.chunks)
        self.assertEqual(out.status,"EXACT_EVIDENCE_MATCHED_SEMANTICS_UNREVIEWED")
        self.assertFalse(out.human_gold)
        self.assertFalse(out.compiler_eligible)
    def test_unknown_source_chunk_rejected(self):
        other=next(x for x in self.chunks if x.subsection=="A")
        entry={**self.cite,"chunk_id":other.chunk_id}
        out=check_provider_grounding(self.prompt,{"status":"DRAFT",
             "fields":{"target_fraction":0.5},
             "per_field_evidence":{"target_fraction":[entry]}},LAW,self.chunks)
        self.assertEqual(out.status,"REJECT")
        self.assertIn("CHUNK_NOT_RETRIEVED:target_fraction",out.errors)
    def test_wrong_quote_and_missing_field_rejected(self):
        for obj in ({"target_fraction":[{**self.cite,"exact_text":"forty percent"}]},
                    {"target_fraction":[]},{}):
            out=check_provider_grounding(self.prompt,{"status":"DRAFT",
                "fields":{"target_fraction":0.5},"per_field_evidence":obj},LAW,self.chunks)
            self.assertEqual(out.status,"REJECT")
    def test_direct_without_evidence_does_not_fake_citation(self):
        q=PolicyQuery("q","SYN",sha256(LAW.encode("utf-8")).hexdigest(),"What target?")
        direct=prepare_prompt(q,"DIRECT")
        out=check_provider_grounding(direct,{"status":"DRAFT","fields":{"year":2030},
            "per_field_evidence":{"year":[self.cite]}},LAW,self.chunks)
        self.assertEqual(out.status,"REJECT")
    def test_abstain_and_source_mutation(self):
        self.assertEqual(check_provider_grounding(self.prompt,{"status":"ABSTAIN"},
            LAW,self.chunks).status,"ABSTAIN")
        self.assertEqual(check_provider_grounding(self.prompt,{"status":"ABSTAIN"},
            LAW+"X",self.chunks).status,"REJECT")

if __name__=="__main__":
    unittest.main()
