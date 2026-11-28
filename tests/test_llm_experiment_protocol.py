"""Safety tests on synthetic input: NO LLM API calls and NO Gold labels."""
import unittest
from dataclasses import replace
import json
from hashlib import sha256
from energy_policy_llm.llm_experiment_protocol import (
    ARMS, PolicyQuery, EvidenceSelection, prepare_prompt, PredictionRecord,
    validate_prediction, verify_evidence_against_source)

TEXT="A distribution cooperative shall meet a fifty percent retail sales target."
SHA=sha256(TEXT.encode("utf-8")).hexdigest()

class LLMProtocolTests(unittest.TestCase):
    def setUp(self):
        self.q=PolicyQuery("SYN-Q","SYN",SHA,"What obligation applies?")
        self.e=(EvidenceSelection("SYN:1","SYN",SHA,0,len(TEXT),TEXT),)

    def test_all_four_arms_have_same_query_and_no_api_calls(self):
        for arm in ARMS:
            p=prepare_prompt(self.q,arm,() if arm=="DIRECT" else self.e,source_text=TEXT)
            self.assertEqual(p.status,"PREPARED_NOT_EXECUTED")
            self.assertFalse(p.human_gold)
            self.assertEqual(p.source_sha256,SHA)
            self.assertEqual(p.evidence_char_count,0 if arm=="DIRECT" else len(TEXT))

    def test_frozen_source_integrity_before_prompt_creation(self):
        verify_evidence_against_source(self.q,TEXT,self.e)
        with self.assertRaisesRegex(ValueError,"digest mismatch"):
            verify_evidence_against_source(self.q,TEXT+"X",self.e)
        wrong=replace(self.e[0],text="A false statute claim")
        with self.assertRaisesRegex(ValueError,"exact frozen-source span"):
            verify_evidence_against_source(self.q,TEXT,(wrong,))

    def test_direct_does_not_receive_rag_and_other_arms_require_it(self):
        with self.assertRaises(ValueError):
            prepare_prompt(self.q,"DIRECT",self.e,source_text=TEXT)
        with self.assertRaises(ValueError):
            prepare_prompt(self.q,"BM25")
        with self.assertRaises(ValueError):
            prepare_prompt(self.q,"FAKE",self.e)

    def test_retrieval_requires_original_frozen_source(self):
        with self.assertRaisesRegex(ValueError,"verified frozen source"):
            prepare_prompt(self.q,"BM25",self.e)

    def test_no_cross_source_or_hidden_context_overrun(self):
        wrong=replace(self.e[0],source_sha256="b"*64)
        with self.assertRaises(ValueError):
            prepare_prompt(self.q,"BM25",(wrong,),source_text=TEXT)
        with self.assertRaises(ValueError):
            prepare_prompt(self.q,"HYBRID_RRF",self.e,max_evidence_chars=10,source_text=TEXT)
        with self.assertRaises(ValueError):
            prepare_prompt(self.q,"BM25",(self.e[0],self.e[0]),source_text=TEXT)

    def test_response_requires_actual_provider_record_and_exact_prompt_hash(self):
        p=prepare_prompt(self.q,"BM25",self.e,source_text=TEXT)
        good=PredictionRecord(self.q.query_id,"BM25",p.prompt_sha256,
                              "REAL_PROVIDER_MODEL_ID","{\"status\":\"ABSTAIN\"}",
                              "test-run",True)
        validated=validate_prediction(p,good)
        self.assertFalse(validated["human_gold"])
        self.assertFalse(validated["compiler_eligible"])
        self.assertEqual(validated["prediction_status"],"ABSTAIN")
        with self.assertRaises(ValueError):
            validate_prediction(p,replace(good,real_model_invoked=False))
        with self.assertRaises(ValueError):
            validate_prediction(p,replace(good,prompt_sha256="a"*64))
        with self.assertRaises(ValueError):
            validate_prediction(p,replace(good,provenance="HUMAN_GOLD"))
        with self.assertRaises(ValueError):
            validate_prediction(p,replace(good,provider_response_json="bad JSON"))

    def test_draft_must_return_field_evidence(self):
        p=prepare_prompt(self.q,"BM25",self.e,source_text=TEXT)
        bad=PredictionRecord("SYN-Q","BM25",p.prompt_sha256,
                             "test-provider","{\"status\":\"DRAFT\"}","test-run",True)
        with self.assertRaisesRegex(ValueError,"field-by-field"):
            validate_prediction(p,bad)
        good=replace(bad,provider_response_json=json.dumps({
            "status":"DRAFT","fields":{"year":2030},"per_field_evidence":{"year":[]}}))
        self.assertEqual(validate_prediction(p,good)["prediction_status"],"DRAFT")

if __name__=="__main__":
    unittest.main()
