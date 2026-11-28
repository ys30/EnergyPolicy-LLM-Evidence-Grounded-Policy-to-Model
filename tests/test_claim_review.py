"""All submissions in these tests are synthetic fixtures, NOT real human review."""
import unittest
from hashlib import sha256
from energy_policy_llm.claim_review import (
    ClaimTask, HumanReview, HumanAdjudication, SupportLabel,
    verify_reviews, agreement_summary, finalize_gold)
from scripts.build_blind_claim_review_queue import build

TEXT="A. By 2030 the law sets fifty percent of retail sales."
DIGEST=sha256(TEXT.encode("utf-8")).hexdigest()

def task():
    return ClaimTask("SYN-1","SYN-PARENT","SYN",DIGEST,
                     "SYN.1(A)","target_fraction","0.5",
                     "Proposed fraction is one-half.",0,len(TEXT))
def review(slot,label=SupportLabel.SUPPORTED):
    return HumanReview("SYN-1",slot,"TEST_HUMAN_"+slot,label,
                       ((0,len(TEXT)),) if label==SupportLabel.SUPPORTED else (),
                       "Synthetic fixture rationale only",True,True)

class ClaimReviewTests(unittest.TestCase):
    def test_independent_review_and_unanimity_do_not_make_gold(self):
        a,b=review("A"),review("B")
        verify_reviews(task(),TEXT,a,b)
        out=agreement_summary([a],[b])
        self.assertEqual(out["raw_agreement"],1.)
        self.assertEqual(out["gold_count"],0)

    def test_disagreement_reports_without_auto_adjudication(self):
        a,b=review("A"),review("B",SupportLabel.CONTRADICTED)
        out=agreement_summary([a],[b])
        self.assertEqual(out["disagreement_ids"],["SYN-1"])
        self.assertEqual(out["gold_count"],0)

    def test_reviewer_identity_and_span_checks(self):
        from dataclasses import replace
        with self.assertRaises(ValueError):
            verify_reviews(task(),TEXT,review("A"),
                           replace(review("B"),reviewer_id="TEST_HUMAN_A"))
        with self.assertRaises(ValueError):
            verify_reviews(task(),TEXT,review("A"),
                           replace(review("B"),supporting_spans=((0,len(TEXT)+10),)))
        with self.assertRaises(ValueError):
            verify_reviews(task(),TEXT+"changed",review("A"),review("B"))

    def test_unattested_review_refused(self):
        with self.assertRaises(ValueError):
            HumanReview("SYN-1","A","someone",SupportLabel.INSUFFICIENT_CONTEXT,
                        (),"Reason",False,True)

    def test_gold_requires_separate_signed_adjudication(self):
        adjud=HumanAdjudication("SYN-1","TEST_HUMAN_C",SupportLabel.SUPPORTED,
                               ((0,len(TEXT)),),"Synthetic adjudication rationale",
                               True,"TEST_HUMAN_A","TEST_HUMAN_B")
        result=finalize_gold(task(),TEXT,review("A"),review("B"),adjud)
        self.assertTrue(result["human_gold"])
        self.assertEqual(result["record_kind"],"HUMAN_ADJUDICATED_CLAIM_ONLY")
        with self.assertRaises(ValueError):
            HumanAdjudication("SYN-1","",SupportLabel.SUPPORTED,
                               ((0,5),),"No adjudicator",True,"A","B")

    def test_adjudicator_must_be_third_independent_person(self):
        with self.assertRaisesRegex(ValueError, "separate from A/B"):
            HumanAdjudication("SYN-1","TEST_HUMAN_A",SupportLabel.SUPPORTED,
                              ((0,len(TEXT)),),"Synthetic conflict fixture",
                              True,"TEST_HUMAN_A","TEST_HUMAN_B")

    def test_blind_queues_have_no_model_suggestions(self):
        pilot={"gold_count":0,"source_id":"NM_COOP_2025","source_sha256":DIGEST,
               "records":[{"annotation_id":"NM-PILOT-8B","provision":"17.9.571.8(B)",
                           "start_char":0,"end_char":len(TEXT),
                           "legal_semantic_type":"TARGET","target_fraction":.4,
                           "review_note":"MODEL SUGGESTION SHOULD NEVER LEAK"}]}
        a,b=build(pilot)
        self.assertEqual(len(a["tasks"]),8)
        for x in (a,b):
            self.assertEqual(x["gold_count"],0)
            self.assertEqual(x["status"],"UNFILLED_HUMAN_REVIEW")
            self.assertNotIn("MODEL SUGGESTION",str(x))
            self.assertNotIn("target_fraction': 0.4",str(x))
            self.assertTrue(all(t["support_label"] is None
                                and t["extracted_claim"] is None for t in x["tasks"]))
if __name__=="__main__":
    unittest.main()
