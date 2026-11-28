import unittest
from energy_policy_llm.error_propagation import compile_synthetic_matrix,synthetic_error_cases

class ErrorPropagationTests(unittest.TestCase):
    def test_synthetic_matrix_compiler_fail_closed(self):
        out=compile_synthetic_matrix()
        self.assertEqual(out["case_count"],7)
        self.assertEqual(out["gold_count"],0)
        self.assertFalse(out["model_generated_errors"])
        self.assertFalse(out["source_is_official_NM"])
        statuses={r["case_id"]:r["compiler_plan"]["status"] for r in out["compiler_cases"]}
        self.assertEqual(statuses["E01"],"SCENARIO_PROXY")
        for k in ("E00","E02","E03","E04","E05","E06"):
            self.assertEqual(statuses[k],"ABSTAIN")
        self.assertEqual(sum(r["downstream_solver_link"] is not None for r in out["compiler_cases"]),1)

    def test_never_claim_legal_equivalence(self):
        out=compile_synthetic_matrix()
        self.assertTrue(all(r["compiler_plan"]["legal_equivalence"] is False
                            for r in out["compiler_cases"]))
        self.assertTrue(all(r["compiler_plan"]["expression"] is None
                            for r in out["compiler_cases"]
                            if r["compiler_plan"]["status"]=="ABSTAIN"))

    def test_no_implicit_future_conditions(self):
        cases={r.case_id:r for r in synthetic_error_cases()}
        rule=cases["E04"].rule
        self.assertEqual(rule.condition_operator,"ALL")
        self.assertEqual(set(rule.condition_ids),{"technical","reliability","affordability"})
        self.assertFalse(rule.human_adjudicated)

if __name__=="__main__":
    unittest.main()
