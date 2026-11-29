"""Synthetic test records only; no real statutes or human adjudications."""
import unittest
from copy import deepcopy
from hashlib import sha256
from energy_policy_llm.atomic_obligations import validate_atomic_claims

SOURCE = "Synthetic rule: cooperative must supply electricity by 2030."
DIGEST = sha256(SOURCE.encode("utf-8")).hexdigest()

def fixture():
    return {"source_sha256": DIGEST, "human_gold_count": 0, "claims": [{
        "atomic_claim_id": "SYN-1",
        "parent_annotation_id": "SYN-PARENT",
        "claim_text": "The cooperative must supply electricity.",
        "legal_semantic_type": "OTHER",
        "status": "AI_DRAFT_UNREVIEWED",
        "evidence_spans": [{"start_char": 0, "end_char": len(SOURCE),
                            "exact_text": SOURCE}],
        "human_gold": False, "compiler_eligible": False
    }]}

class AtomicObligationTests(unittest.TestCase):
    def test_validated_draft_is_not_gold(self):
        result = validate_atomic_claims(fixture(), SOURCE)
        self.assertEqual(result["validated_atomic_drafts"], 1)
        self.assertEqual(result["human_gold_count"], 0)

    def test_false_provenance_and_gold_promotion(self):
        x = fixture()
        x["claims"][0]["human_gold"] = True
        with self.assertRaises(ValueError):
            validate_atomic_claims(x, SOURCE)
        x = fixture()
        x["claims"][0]["status"] = "HUMAN_ADJUDICATED_GOLD"
        with self.assertRaises(ValueError):
            validate_atomic_claims(x, SOURCE)

    def test_wrong_source_and_quote(self):
        with self.assertRaises(ValueError):
            validate_atomic_claims(fixture(), SOURCE + " changed")
        x = fixture()
        x["claims"][0]["evidence_spans"][0]["exact_text"] = "fabricated"
        with self.assertRaises(ValueError):
            validate_atomic_claims(x, SOURCE)

    def test_duplicate_claims_and_missing_parent(self):
        x = fixture()
        x["claims"].append(deepcopy(x["claims"][0]))
        with self.assertRaises(ValueError):
            validate_atomic_claims(x, SOURCE)
        x = fixture()
        x["claims"][0]["parent_annotation_id"] = ""
        with self.assertRaises(ValueError):
            validate_atomic_claims(x, SOURCE)

if __name__ == "__main__":
    unittest.main()
