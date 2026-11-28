"""Make neutral A/B field-review queues, without prefilled AI labels or claims.

These queues are NOT a field Gold corpus. Reviewers first independently
extract propositions, then a separate claim-support adjudication may follow.
"""
import json
from pathlib import Path

FIELDS=("legal_type","obligated_entity","target_metric_and_denominator",
        "target_fraction","target_year","conditions_and_exceptions",
        "cross_references","compilation_eligibility")

def build(pilot: dict) -> tuple[dict,dict]:
    if pilot.get("gold_count") != 0 or pilot.get("source_id") != "NM_COOP_2025":
        raise ValueError("Expected unadjudicated frozen NM cooperative pilot")
    tasks=[]
    for record in pilot["records"]:
        for field in FIELDS:
            tasks.append({
                "task_id":record["annotation_id"]+":"+field,
                "source_id":pilot["source_id"],
                "source_sha256":pilot["source_sha256"],
                "provision":record["provision"],
                "source_start_char":record["start_char"],
                "source_end_char":record["end_char"],
                "field_to_review":field,
                "instruction":"Independently examine the full official clause and any necessary cross-references; provide your own claim, verbatim evidence spans, evidence-support label and explanation. Leave unresolved fields explicitly unresolved.",
                "extracted_claim":None,"field_value":None,
                "support_label":None,"supporting_spans":[],
                "rationale":None,
                "human_attested":False,
            })
    outputs=[]
    for slot in ("A","B"):
        outputs.append({
            "schema_version":"blind_human_claim_review_v1",
            "source_id":pilot["source_id"],
            "source_sha256":pilot["source_sha256"],
            "reviewer_slot":slot,"reviewer_id":None,
            "status":"UNFILLED_HUMAN_REVIEW",
            "gold_count":0,
            "tasks":[dict(task) for task in tasks]
        })
    return outputs[0],outputs[1]

def main():
    pilot=json.loads(Path("data/policies/nm_coop_five_clause_pilot_v1.json").read_text(encoding="utf-8"))
    a,b=build(pilot)
    out=Path("outputs/blind_human_claim_review")
    out.mkdir(parents=True,exist_ok=True)
    (out/"Reviewer_A_blank.json").write_text(json.dumps(a,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    (out/"Reviewer_B_blank.json").write_text(json.dumps(b,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    assert len(a["tasks"]) == len(b["tasks"]) == 5*len(FIELDS)
    assert all(t["support_label"] is None and t["extracted_claim"] is None
               and not t["human_attested"] for t in a["tasks"]+b["tasks"])
    print(json.dumps({"slots":["A","B"],"tasks_per_reviewer":len(a["tasks"]),
                      "gold_count":0,"status":"BLANK_NEUTRAL_TASKS_ONLY"},indent=2))

if __name__=="__main__":
    main()
