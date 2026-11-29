"""Synthetic fixtures: paired prompt readiness must never be called LLM accuracy."""
import unittest

from energy_policy_llm.paired_cohort import paired_cohort_report
from energy_policy_llm.four_arm_audit import ARMS


def fixture():
    rows = []
    for q in ("q1", "q2"):
        for arm in ARMS:
            row = {"query_id": q, "arm": arm,
                   "status": "PREPARED_NOT_EXECUTED"}
            if q == "q2" and arm == "STRUCTURE_AWARE":
                row.update(status="ABSTAIN_CONTEXT_ASSEMBLY",
                           reason="EVIDENCE_EXCEEDS_BUDGET")
            rows.append(row)
    return {
        "kind": "REAL_EMBEDDING_OFFICIAL_PROMPT_PREPARATION_NO_LLM_CALLS",
        "llm_calls": 0, "human_gold_count": 0, "records": rows
    }


class PairedCohortTests(unittest.TestCase):
    def test_complete_case_and_intention_to_process_are_distinct(self):
        r = paired_cohort_report(fixture())
        self.assertEqual(r["total_questions_intention_to_process"], 2)
        self.assertEqual(r["fully_prepared_paired_questions"], 1)
        self.assertEqual(r["complete_case_query_ids"], ["q1"])
        self.assertEqual(r["paired_arm_observations_available"], 4)
        self.assertEqual(r["intention_to_process_arm_slots"], 8)
        self.assertEqual(r["incomplete_case_questions"][0]["not_prepared_arms"],
                         ["STRUCTURE_AWARE"])
        self.assertFalse(r["llm_accuracy_measured"])
        self.assertEqual(r["human_gold_count"], 0)

    def test_duplicate_arm_rejected(self):
        x = fixture()
        x["records"].append(dict(x["records"][0]))
        with self.assertRaises(ValueError):
            paired_cohort_report(x)

    def test_gold_promotion_rejected(self):
        x = fixture()
        x["human_gold_count"] = 1
        with self.assertRaises(ValueError):
            paired_cohort_report(x)


if __name__ == "__main__":
    unittest.main()
