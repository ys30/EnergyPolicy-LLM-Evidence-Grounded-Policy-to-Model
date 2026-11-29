"""Paired cohort audit for four-arm experiments; never an accuracy metric.

Keeps all source questions in the intention-to-process denominator, and
separately identifies questions with four ready prompts. No human Gold is
inferred from this diagnostic.
"""
from collections import defaultdict
from energy_policy_llm.four_arm_audit import ARMS, readiness_report


def paired_cohort_report(manifest: dict) -> dict:
    readiness_report(manifest)  # Validate official origin, unique allocation, and zero Gold.
    grouped = defaultdict(dict)
    for row in manifest["records"]:
        grouped[row["query_id"]][row["arm"]] = row
    complete = []
    incomplete = []
    for query_id in sorted(grouped):
        by_arm = grouped[query_id]
        missing = [arm for arm in ARMS
                   if by_arm[arm]["status"] != "PREPARED_NOT_EXECUTED"]
        if missing:
            incomplete.append({
                "query_id": query_id,
                "not_prepared_arms": missing,
                "failure_reasons": {
                    arm: by_arm[arm].get("reason", "UNSPECIFIED")
                    for arm in missing
                },
            })
        else:
            complete.append(query_id)
    return {
        "kind": "PAIRED_COHORT_READINESS_NOT_ACCURACY",
        "total_questions_intention_to_process": len(grouped),
        "fully_prepared_paired_questions": len(complete),
        "complete_case_query_ids": complete,
        "incomplete_case_questions": incomplete,
        "paired_arm_observations_available": len(complete) * len(ARMS),
        "intention_to_process_arm_slots": len(grouped) * len(ARMS),
        "human_gold_count": 0,
        "llm_accuracy_measured": False,
        "interpretation": (
            "Complete-case comparisons exclude any question with a missing arm. "
            "Intention-to-process analysis retains all questions and must explicitly "
            "count each preparation abstention. Neither is a legal accuracy score."
        ),
    }

def main():
    import argparse
    import json
    from pathlib import Path
    p = argparse.ArgumentParser()
    p.add_argument("--prepared", type=Path,
                   default=Path("outputs/llm_experiment/official_four_arms_prepared.json"))
    args = p.parse_args()
    result = paired_cohort_report(json.loads(args.prepared.read_text(encoding="utf-8")))
    target = args.prepared.with_name("official_four_arm_paired_cohort.json")
    target.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
