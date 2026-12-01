"""Synthetic fixtures only, never real adjudicated source records."""
import unittest
from hashlib import sha256
from scripts.verify_pilot_source import verify_pilot_source

TEXT = "Synthetic section A requires test documentation.\nSection B is conditional."
HASH = sha256(TEXT.encode("utf-8")).hexdigest()

def fixture():
    return {"source_id": "NM_COOP_2025", "source_sha256": HASH,
            "gold_count": 0,
            "records": [{"annotation_id": "TEST-A", "provision": "TEST.1(A)",
                         "start_char": 0, "end_char": 43}]}

class PilotSourceAuditTests(unittest.TestCase):
    def test_verified_source_offsets_without_gold(self):
        r = verify_pilot_source(fixture(), TEXT, {
            "source_id": "NM_COOP_2025", "normalized_text_sha256": HASH})
        self.assertEqual(r["verified_nonempty_offsets"], 1)
        self.assertEqual(r["human_gold_count"], 0)
        self.assertFalse(r["semantic_clause_identity_verified"])

    def test_source_drift_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "VERSION_DRIFT"):
            verify_pilot_source(fixture(), TEXT+" added")

    def test_capture_manifest_mismatch_rejected(self):
        with self.assertRaises(ValueError):
            verify_pilot_source(fixture(), TEXT, {
                "source_id": "NM_COOP_2025", "normalized_text_sha256": "0"*64})

    def test_out_of_bounds_and_duplicate_ids(self):
        x = fixture()
        x["records"][0]["end_char"] = len(TEXT) + 1
        with self.assertRaises(ValueError):
            verify_pilot_source(x, TEXT)
        x = fixture()
        x["records"].append(dict(x["records"][0]))
        with self.assertRaises(ValueError):
            verify_pilot_source(x, TEXT)

    def test_cannot_claim_gold(self):
        x = fixture()
        x["gold_count"] = 1
        with self.assertRaises(ValueError):
            verify_pilot_source(x, TEXT)

if __name__ == "__main__":
    unittest.main()
