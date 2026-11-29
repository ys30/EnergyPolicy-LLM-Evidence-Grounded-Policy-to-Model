"""Explicitly opt-in paid OpenAI Responses API run for frozen official RAG arms.

Cannot execute without OPENAI_API_KEY plus --execute-paid-api. No mock responses,
and provider IDs, usage, prompts and raw unreviewed JSON are recorded.
"""
import argparse, json, os
from dataclasses import asdict
from hashlib import sha256
from energy_policy_llm.legal_chunker import chunk_legal_text
from energy_policy_llm.provider_evidence_gate import check_provider_grounding
from energy_policy_llm.provider_policy_adapter import provider_draft_to_unverified_ir
from energy_policy_llm.four_arm_audit import provider_triage
from pathlib import Path
from dataclasses import fields
from energy_policy_llm.llm_experiment_protocol import (
    PreparedPrompt, PredictionRecord, validate_prediction)

def run(input_path:Path, output:Path,model_id:str,execute_paid_api:bool,
        max_calls:int=20, source_root:Path=Path("outputs/official_corpus")):
    report=json.loads(input_path.read_text(encoding="utf-8"))
    if report["kind"]!="REAL_EMBEDDING_OFFICIAL_PROMPT_PREPARATION_NO_LLM_CALLS":
        raise ValueError("Incorrect source manifest")
    if not execute_paid_api:
        raise ValueError("Paid API execution requires explicit --execute-paid-api")
    if not os.environ.get("OPENAI_API_KEY"):
        raise ValueError("OPENAI_API_KEY required; set in GitHub Actions secrets")
    # Verify the captured frozen corpus against the preparation manifest.
    source_manifest=json.loads((source_root/"capture_manifest.json").read_text(encoding="utf-8"))
    corpus={}
    for src in source_manifest["sources"]:
        sid=src["source_id"]
        data=(source_root/src["snapshot_file"]).read_bytes()
        digest=sha256(data).hexdigest()
        if digest!=src["normalized_text_sha256"] or digest!=report["source_sha256s"].get(sid):
            raise ValueError("Source changed between preparation and paid inference")
        text=data.decode("utf-8")
        corpus[sid]=(text,chunk_legal_text(text,sid))
    from openai import OpenAI
    client=OpenAI()
    results=[]
    eligible=[r for r in report["records"] if r["status"]=="PREPARED_NOT_EXECUTED"]
    if not eligible or len(eligible)>max_calls:
        raise ValueError("Unsafe or empty request count; cap is enforced")
    for item in eligible:
        prompt=PreparedPrompt(**item["prompt"])
        response=client.responses.create(
            model=model_id,
            input=[{"role":"user","content":prompt.prompt}],
            store=False,
        )
        if response.status!="completed" or not response.output_text:
            results.append({"query_id":prompt.query_id,"arm":prompt.arm,
                            "prompt_sha256":prompt.prompt_sha256,
                            "status":"PROVIDER_INCOMPLETE_UNREVIEWED",
                            "response_id":response.id,
                            "human_gold":False,"compiler_eligible":False})
            continue
        try:
            pred=PredictionRecord(prompt.query_id,prompt.arm,prompt.prompt_sha256,
                  response.model,response.output_text,response.id,True)
            accepted=validate_prediction(prompt,pred)
            original,chunks=corpus[prompt.source_id]
            grounded=check_provider_grounding(prompt,accepted["parsed_response"],original,chunks)
            adapter=provider_draft_to_unverified_ir(
                prompt,accepted["parsed_response"],original,chunks,
                source_ambiguities=tuple(item.get("source_ambiguities",())),
                unresolved_references=tuple(item.get("unresolved_references",())))
            if adapter.human_gold or adapter.compiler_eligible:
                raise AssertionError("Unreviewed provider drafts cannot be executable Gold")
            results.append({**accepted,
                "grounding_gate":asdict(grounded),
                "policy_ir_bridge":asdict(adapter),
                "provider_usage":response.usage.model_dump() if response.usage is not None else None})
        except ValueError as exc:
            # Do not assume all model responses are parseable or grounded.
            results.append({"query_id":prompt.query_id,"arm":prompt.arm,
                            "prompt_sha256":prompt.prompt_sha256,
                            "status":"INVALID_PROVIDER_OUTPUT_UNREVIEWED",
                            "response_id":response.id,"reason":str(exc),
                            "raw_response":response.output_text,
                            "human_gold":False,"compiler_eligible":False})
    output.parent.mkdir(parents=True,exist_ok=True)
    result={"kind":"REAL_PROVIDER_OUTPUTS_UNREVIEWED_NO_GOLD",
            "llm_calls":len(eligible),"model_id_requested":model_id,
            "source_prompt_manifest":str(input_path),
            "human_gold_count":0,"compiler_executions":0,
            "prompt_arms_total":len(report["records"]),"records":results}
    output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    triage=provider_triage(report,result)
    output.with_name("official_four_arm_provider_triage.json").write_text(
        json.dumps(triage,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({"llm_calls":len(eligible),"validated_records":
        sum(x["status"]=="PROVIDER_OUTPUT_UNREVIEWED" for x in results),
        "invalid_or_incomplete":sum(x["status"]!="PROVIDER_OUTPUT_UNREVIEWED" for x in results),
        "gold_count":0,"output":str(output)},indent=2))
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--input",type=Path,default=Path("outputs/llm_experiment/official_four_arms_prepared.json"))
    p.add_argument("--output",type=Path,default=Path("outputs/llm_experiment/official_four_arms_responses_unreviewed.json"))
    p.add_argument("--model",required=True)
    p.add_argument("--execute-paid-api",action="store_true")
    p.add_argument("--max-calls",type=int,default=20)
    p.add_argument("--source-root",type=Path,default=Path("outputs/official_corpus"))
    a=p.parse_args()
    run(a.input,a.output,a.model,a.execute_paid_api,a.max_calls,a.source_root)
