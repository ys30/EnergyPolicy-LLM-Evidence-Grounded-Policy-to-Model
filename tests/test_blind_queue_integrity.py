"""All audit tests use unreviewed synthetic source metadata, not human labels."""
import unittest
from copy import deepcopy
from hashlib import sha256

from scripts.build_blind_claim_review_queue import build
from scripts.audit_blind_review_queues import audit_blank_queues

SHA = sha256(b"synthetic source fixture").hexdigest()


def fixture():
    pilot = {
        "gold_count": 0, "source_id": "NM_COOP_2025",
        "source_sha256": SHA,
        "records": [
            {"annotation_id": "SYN-A", "provision": "SYN.1(A)",
             "start_char": 0, "end_char": 10,
             "target_fraction": 0.4, "review_note": "MODEL LABEL MUST NOT LEAK"},
            {"annotation_id": "SYN-B", "provision": "SYN.1(B)",
             "start_char": 10, "end_char": 20},
        ],
    }
    a, b = build(pilot)
    return pilot, a, b


class BlankQueueAuditTests(unittest.TestCase):
    def test_complete_blind_paired_queues(self):
        pilot, a, b = fixture()
        result = audit_blank_queues(pilot, a, b)
        self.assertEqual(result["neutral_queue_integrity"], "PASS")
        self.assertEqual(result["unique_field_tasks_per_reviewer"], 16)
        self.assertEqual(result["human_gold_count"], 0)
        self.assertFalse(result["source_text_verified_by_this_audit"])

    def test_detects_prefilled_suggestion(self):
        pilot, a, b = fixture()
        a["tasks"][0]["field_value"] = "0.4"
        with self.assertRaises(ValueError):
            audit_blank_queues(pilot, a, b)

    def test_detects_missing_and_duplicate_tasks(self):
        pilot, a, b = fixture()
        b["tasks"].pop()
        with self.assertRaises(ValueError):
            audit_blank_queues(pilot, a, b)
        pilot, a, b = fixture()
        b["tasks"][0] = deepcopy(b["tasks"][1])
        with self.assertRaises(ValueError):
            audit_blank_queues(pilot, a, b)

    def test_detects_reviewer_identity_or_instruction_leak(self):
        pilot, a, b = fixture()
        b["reviewer_id"] = "PERSON"
        with self.assertRaises(ValueError):
            audit_blank_queues(pilot, a, b)
        pilot, a, b = fixture()
        b["tasks"][0]["instruction"] += " use model answer"
        with self.assertRaises(ValueError):
            audit_blank_queues(pilot, a, b)

    def test_rejects_gold_and_bad_offsets(self):
        pilot, a, b = fixture()
        pilot["gold_count"] = 1
        with self.assertRaises(ValueError):
            audit_blank_queues(pilot, a, b)
        pilot, a, b = fixture()
        pilot["records"][0]["end_char"] = 0
        with self.assertRaises(ValueError):
            audit_blank_queues(pilot, a, b)


if __name__ == "__main__":
    unittest.main()
