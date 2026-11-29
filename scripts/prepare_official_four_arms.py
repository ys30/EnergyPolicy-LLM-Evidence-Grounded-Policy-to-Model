"""Prepare 4-arm official-source prompts with actual BM25+semantic ranks.

This stage performs real embeddings, but ZERO LLM inference. Probe questions
are provision-seeded and NOT held-out human-Gold evaluation instances.
"""
import argparse, json
from pathlib import Path
from hashlib import sha256
from dataclasses import asdict
from energy_policy_llm.legal_chunker import chunk_legal_text, verify_chunks
from energy_policy_llm.retrievers import BM25LegalRetriever
from energy_policy_llm.hybrid_retrieval import HybridRetriever,SentenceTransformerEncoder
from energy_policy_llm.reference_graph import build_reference_graph
from energy_policy_llm.evidence_bundle import assemble_evidence
from energy_policy_llm.llm_experiment_protocol import (
    ARMS,PolicyQuery,EvidenceSelection,prepare_prompt)
from scripts.run_official_hybrid_rag import PROBES

def prepare(root:Path, out:Path, model_id:str, top_k:int=2, max_chars:int=6500):
    if top_k<1 or max_chars<1:
        raise ValueError("Positive top-k and budget required")
    from huggingface_hub import model_info
    resolved=model_info(model_id).sha
    encoder=SentenceTransformerEncoder(model_id,revision=resolved)
    manifest=json.loads((root/"capture_manifest.json").read_text(encoding="utf-8"))
    all_subs=[]; by_source={}
    for src in manifest["sources"]:
        sid=src["source_id"]
        blob=(root/src["snapshot_file"]).read_bytes()
        if sha256(blob).hexdigest()!=src["normalized_text_sha256"]:
            raise ValueError("Frozen source digest mismatch")
        text=blob.decode("utf-8")
        chunks=chunk_legal_text(text,sid)
        verify_chunks(text,chunks)
        by_source[sid]={"text":text,"chunks":chunks,"digest":src["normalized_text_sha256"]}
        all_subs.extend(c for c in chunks if c.subsection is not None)
    bm=BM25LegalRetriever(all_subs)
    hybrid=HybridRetriever(all_subs,encoder=encoder,encoder_id=model_id+"@"+resolved)
    records=[]
    for sid,section,subsection,question in PROBES:
        c=by_source[sid]
        query=PolicyQuery(f"{sid}:{section}:{subsection}",sid,c["digest"],question)
        raw={
            "DIRECT":[],
            "BM25":[h.chunk for h in bm.search(question,top_k,source_id=sid)],
            "HYBRID_RRF":[h.chunk for h in hybrid.search(question,top_k,source_id=sid)],
        }
        edges=build_reference_graph(c["chunks"],manually_flagged={
            ("17.9.571.11","17.9.571.13"):"suspected original cross-reference mismatch"})
        bundle=assemble_evidence(question,sid,bm,c["chunks"],edges,
                                 top_k=top_k,max_chunks=3)
        raw["STRUCTURE_AWARE"]=list(bundle.evidence_chunks)
        for arm in ARMS:
            pieces=[EvidenceSelection(x.chunk_id,x.source_id,x.source_sha256,
                        x.start_char,x.end_char,x.exact_text) for x in raw[arm]]
            entry={"query_id":query.query_id,"arm":arm,"retrieval_chunk_count":len(pieces),
                   "source_ambiguities":list(bundle.source_ambiguities) if arm=="STRUCTURE_AWARE" else [],
                   "unresolved_references":list(bundle.unresolved_references) if arm=="STRUCTURE_AWARE" else []}
            try:
                prompt=prepare_prompt(query,arm,pieces,source_text=c["text"],max_evidence_chars=max_chars)
                entry["prompt"]=asdict(prompt)
                entry["status"]="PREPARED_NOT_EXECUTED"
            except ValueError as exc:
                # Never truncate a legal clause, remove an exception or silently
                # boost one arm's evidence budget.
                entry["status"]="ABSTAIN_CONTEXT_ASSEMBLY"
                entry["reason"]=str(exc)
            records.append(entry)
    report={"kind":"REAL_EMBEDDING_OFFICIAL_PROMPT_PREPARATION_NO_LLM_CALLS",
            "model_id":model_id,"model_revision":resolved,
            "source_sha256s":{sid:x["digest"] for sid,x in by_source.items()},
            "retrieval_top_k":top_k,"max_evidence_chars":max_chars,
            "probe_origin":"AI_SEEDED_NOT_GOLD",
            "human_gold_count":0,"llm_calls":0,"records":records}
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({"model_revision":resolved,"total_arms":len(records),
            "prepared":sum(r["status"]=="PREPARED_NOT_EXECUTED" for r in records),
            "context_abstentions":sum(r["status"]=="ABSTAIN_CONTEXT_ASSEMBLY" for r in records),
            "llm_calls":0,"gold_count":0},indent=2))
    return report

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--root",type=Path,default=Path("outputs/official_corpus"))
    p.add_argument("--output",type=Path,default=Path("outputs/llm_experiment/official_four_arms_prepared.json"))
    p.add_argument("--model-id",default="sentence-transformers/all-MiniLM-L6-v2")
    p.add_argument("--top-k",type=int,default=2)
    p.add_argument("--max-chars",type=int,default=6500)
    a=p.parse_args()
    prepare(a.root,a.output,a.model_id,a.top_k,a.max_chars)
