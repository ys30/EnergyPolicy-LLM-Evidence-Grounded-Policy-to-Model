"""Synthetic fixtures only. No actual legal claims, provider calls or Gold."""
import unittest
from copy import deepcopy
from energy_policy_llm.four_arm_audit import readiness_report, provider_triage

ARMS=("DIRECT","BM25","HYBRID_RRF","STRUCTURE_AWARE")

def prepared():
    rows=[]
    for arm in ARMS:
        row={"query_id":"SYN","arm":arm,"status":"PREPARED_NOT_EXECUTED",
             "prompt":{"prompt_sha256":"a"*64}}
        if arm=="STRUCTURE_AWARE":
            row={"query_id":"SYN","arm":arm,"status":"ABSTAIN_CONTEXT_ASSEMBLY",
                 "reason":"Evidence exceeds budget","source_ambiguities":["original law unresolved"]}
        rows.append(row)
    return {"kind":"REAL_EMBEDDING_OFFICIAL_PROMPT_PREPARATION_NO_LLM_CALLS",
            "llm_calls":0,"human_gold_count":0,"records":rows}

class AuditTests(unittest.TestCase):
    def test_readiness_preserves_abstentions(self):
        data=readiness_report(prepared())
        self.assertEqual(data["question_count"],1)
        self.assertEqual(data["record_count"],4)
        self.assertEqual(data["per_arm"]["STRUCTURE_AWARE"]["context_abstentions"],1)
        self.assertEqual(data["per_arm"]["BM25"]["prepared"],1)
        self.assertEqual(len(data["nonprepared"]),1)
        self.assertEqual(data["gold_count"],0)

    def test_incomplete_question_allocation_fails(self):
        x=prepared();x["records"].pop()
        with self.assertRaisesRegex(ValueError,"Incomplete four-arm"):
            readiness_report(x)

    def test_provider_rejections_and_abstentions_not_hidden(self):
        response={"kind":"REAL_PROVIDER_OUTPUTS_UNREVIEWED_NO_GOLD",
                  "human_gold_count":0,"compiler_executions":0,
                  "records":[{"query_id":"SYN","arm":"BM25","prompt_sha256":"a"*64,
                              "status":"PROVIDER_OUTPUT_UNREVIEWED",
                              "prediction_status":"DRAFT",
                              "grounding_gate":{"status":"REJECT","human_gold":False,
                                               "compiler_eligible":False},
                              "human_gold":False,"compiler_eligible":False},
                             {"query_id":"SYN","arm":"DIRECT","prompt_sha256":"a"*64,
                              "status":"PROVIDER_OUTPUT_UNREVIEWED",
                              "prediction_status":"ABSTAIN",
                              "grounding_gate":{"status":"ABSTAIN",
                                               "human_gold":False,"compiler_eligible":False},
                              "human_gold":False,"compiler_eligible":False}]}
        out=provider_triage(prepared(),response)
        self.assertEqual(out["response_count"],2)
        self.assertEqual(out["unreturned_prepared_count"],1)
        self.assertEqual(out["per_arm"]["BM25"]["rejected_or_unverified"],1)
        self.assertEqual(out["per_arm"]["DIRECT"]["abstained"],1)
        self.assertFalse(any(x["safe_for_compiler"] for x in out["records"]))

    def test_cannot_mark_gold_or_change_prompt(self):
        response={"kind":"REAL_PROVIDER_OUTPUTS_UNREVIEWED_NO_GOLD",
                  "human_gold_count":0,"compiler_executions":0,
                  "records":[{"query_id":"SYN","arm":"DIRECT","prompt_sha256":"b"*64,
                              "status":"PROVIDER_INCOMPLETE_UNREVIEWED",
                              "human_gold":False,"compiler_eligible":False}]}
        with self.assertRaisesRegex(ValueError,"prompt hash"):
            provider_triage(prepared(),response)
        response["records"][0]["prompt_sha256"]="a"*64
        response["records"][0]["human_gold"]=True
        with self.assertRaisesRegex(ValueError,"human Gold"):
            provider_triage(prepared(),response)

if __name__=="__main__":
    unittest.main()
