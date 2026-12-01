"""Synthetic blank atomization task tests only."""
import unittest
from scripts.build_atomic_review_scaffold import make_atomic_review_scaffold

def pilot():
    return {"source_id":"NM_COOP_2025","source_sha256":"a"*64,
            "gold_count":0,"records":[
                {"annotation_id":"TEST-A","provision":"SYN.1","start_char":0,"end_char":12},
                {"annotation_id":"TEST-B","provision":"SYN.2","start_char":12,"end_char":25}
            ]}

class AtomicReviewScaffoldTests(unittest.TestCase):
    def test_neutral_and_blank(self):
        result=make_atomic_review_scaffold(pilot())
        self.assertEqual(len(result["tasks"]),2)
        self.assertEqual(result["gold_count"],0)
        for task in result["tasks"]:
            self.assertEqual(task["human_identified_atomic_claims"],[])
            self.assertIsNone(task["reviewer_id"])
            self.assertFalse(task["human_attested"])
            self.assertNotIn("target_fraction",task)

    def test_reject_gold_and_duplicate_parents(self):
        x=pilot()
        x["gold_count"]=1
        with self.assertRaises(ValueError):
            make_atomic_review_scaffold(x)
        x=pilot()
        x["records"][1]["annotation_id"]="TEST-A"
        with self.assertRaises(ValueError):
            make_atomic_review_scaffold(x)

if __name__=="__main__":
    unittest.main()
