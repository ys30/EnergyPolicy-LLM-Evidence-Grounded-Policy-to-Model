"""Auditable experiment readiness and downstream model-output triage.

Counts are workflow/grounding diagnostics, NEVER LLM accuracy or legal Gold.
"""
from collections import Counter
from pathlib import Path
import json

ARMS=("DIRECT","BM25","HYBRID_RRF","STRUCTURE_AWARE")

def readiness_report(manifest: dict) -> dict:
    if manifest.get("kind")!="REAL_EMBEDDING_OFFICIAL_PROMPT_PREPARATION_NO_LLM_CALLS":
        raise ValueError("Unrecognized official preparation manifest")
    if manifest.get("llm_calls")!=0 or manifest.get("human_gold_count")!=0:
        raise ValueError("Prepared input cannot have model outputs or Gold")
    rows=manifest.get("records")
    if not isinstance(rows,list):
        raise ValueError("Missing preparation records")
    identities=[(r["query_id"],r["arm"]) for r in rows]
    if len(identities)!=len(set(identities)):
        raise ValueError("Duplicate question/arm identity")
    queries={r["query_id"] for r in rows}
    for q in queries:
        if {r["arm"] for r in rows if r["query_id"]==q} != set(ARMS):
            raise ValueError("Incomplete four-arm question allocation")
    counts={}
    for arm in ARMS:
        group=[r for r in rows if r["arm"]==arm]
        counts[arm]={
            "prepared":sum(r["status"]=="PREPARED_NOT_EXECUTED" for r in group),
            "context_abstentions":sum(r["status"]=="ABSTAIN_CONTEXT_ASSEMBLY" for r in group),
            "other_statuses":sum(r["status"] not in ("PREPARED_NOT_EXECUTED","ABSTAIN_CONTEXT_ASSEMBLY")
                                 for r in group)}
    failures=[{"query_id":r["query_id"],"arm":r["arm"],
               "reason":r.get("reason","UNSPECIFIED"),"source_ambiguities":r.get("source_ambiguities",[])}
              for r in rows if r["status"]!="PREPARED_NOT_EXECUTED"]
    return {"kind":"PROMPT_READINESS_DIAGNOSTIC_NOT_ACCURACY",
            "question_count":len(queries),"record_count":len(rows),
            "per_arm":counts,"nonprepared":failures,
            "gold_count":0,"real_llm_calls":0,
            "score_interpretation":"Preparation statistics only, NOT retrieval or field extraction accuracy"}

def provider_triage(prepared: dict, responses: dict) -> dict:
    """Summarize returned provider outputs without silently dropping abstentions."""
    readiness=readiness_report(prepared)
    if responses.get("kind")!="REAL_PROVIDER_OUTPUTS_UNREVIEWED_NO_GOLD":
        raise ValueError("Expected unreviewed genuine-provider output")
    if responses.get("human_gold_count")!=0 or responses.get("compiler_executions")!=0:
        raise ValueError("Provider results must not claim Gold or executable compilation")
    eligible={(r["query_id"],r["arm"]):r for r in prepared["records"]
              if r["status"]=="PREPARED_NOT_EXECUTED"}
    seen=set()
    outcomes=[]
    for r in responses["records"]:
        key=(r.get("query_id"),r.get("arm"))
        if key in seen or key not in eligible:
            raise ValueError("Duplicate or unknown provider response identity")
        seen.add(key)
        if r.get("human_gold") is not False or r.get("compiler_eligible") is not False:
            raise ValueError("Unsafe provider response claims human Gold or compilation eligibility")
        expected=eligible[key]["prompt"]["prompt_sha256"]
        if r.get("prompt_sha256")!=expected:
            raise ValueError("Provider prediction prompt hash mismatch")
        gate=r.get("grounding_gate") or {}
        if gate.get("human_gold") is True or gate.get("compiler_eligible") is True:
            raise ValueError("Grounding gate claims illegal promotion")
        outcomes.append({"query_id":key[0],"arm":key[1],
                         "provider_status":r["status"],
                         "prediction_status":r.get("prediction_status","UNKNOWN"),
                         "grounding_status":gate.get("status","NOT_RUN"),
                         "safe_for_compiler":False})
    per_arm={}
    for arm in ARMS:
        group=[x for x in outcomes if x["arm"]==arm]
        per_arm[arm]={"provider_records":len(group),
                      "abstained":sum(x["prediction_status"]=="ABSTAIN" for x in group),
                      "exact_quote_matched_not_semantics":sum(
                          x["grounding_status"]=="EXACT_EVIDENCE_MATCHED_SEMANTICS_UNREVIEWED"
                          for x in group),
                      "rejected_or_unverified":sum(
                          x["grounding_status"] in ("REJECT","NOT_RUN") for x in group)}
    return {"kind":"PROVIDER_GROUNDING_TRIAGE_NOT_ACCURACY",
            "per_arm":per_arm,"response_count":len(outcomes),
            "unreturned_prepared_count":len(eligible)-len(outcomes),
            "not_prepared_count":len(readiness["nonprepared"]),
            "gold_count":0,"compiler_executions":0,
            "records":outcomes}

def main():
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--prepared",type=Path,
                        default=Path("outputs/llm_experiment/official_four_arms_prepared.json"))
    parser.add_argument("--responses",type=Path,default=None,
                        help="Optional real-provider JSON; never fabricate unavailable predictions")
    args=parser.parse_args()
    obj=json.loads(args.prepared.read_text(encoding="utf-8"))
    readiness=readiness_report(obj)
    out=args.prepared.with_name("official_four_arm_readiness.json")
    out.write_text(json.dumps(readiness,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(readiness,indent=2))
    if args.responses is not None:
        response=json.loads(args.responses.read_text(encoding="utf-8"))
        triage=provider_triage(obj,response)
        dest=args.responses.with_name("official_four_arm_provider_triage.json")
        dest.write_text(json.dumps(triage,indent=2)+"\n",encoding="utf-8")
        print(json.dumps({"provider_triage":str(dest),"response_count":
                          triage["response_count"],"gold_count":0},indent=2))
if __name__=="__main__":
    main()
