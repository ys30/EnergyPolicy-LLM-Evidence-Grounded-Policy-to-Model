"""Four-arm LLM experiment input contract; zero fabricated calls or Gold.

This module prepares identical tasks for Direct, BM25, Hybrid, and
Structure-Aware RAG. Actual LLM execution is intentionally a separate,
explicit provider action. Never count prepared prompts as LLM predictions.
"""
from dataclasses import dataclass, asdict
from hashlib import sha256
from typing import Sequence
import json

ARMS=("DIRECT","BM25","HYBRID_RRF","STRUCTURE_AWARE")

@dataclass(frozen=True)
class PolicyQuery:
    query_id: str
    source_id: str
    source_sha256: str
    query: str
    def __post_init__(self):
        if not self.query_id or not self.source_id or not self.query:
            raise ValueError("Empty query metadata")
        if len(self.source_sha256)!=64:
            raise ValueError("Expected frozen source hash")

@dataclass(frozen=True)
class EvidenceSelection:
    chunk_id: str
    source_id: str
    source_sha256: str
    start_char: int
    end_char: int
    text: str
    def __post_init__(self):
        if not (self.chunk_id and self.source_id and self.text
                and 0<=self.start_char<self.end_char):
            raise ValueError("Invalid evidence selection")

@dataclass(frozen=True)
class PreparedPrompt:
    query_id: str
    arm: str
    source_id: str
    source_sha256: str
    prompt_sha256: str
    prompt: str
    evidence_ids: tuple[str,...]
    evidence_char_count: int
    status: str = "PREPARED_NOT_EXECUTED"
    human_gold: bool = False

POLICY_INSTRUCTION = (
    "You are extracting a DRAFT structured energy-law proposition, not issuing "
    "a legal-compliance decision. Only claim what supplied evidence supports. "
    "Preserve applicability, numerator/denominator, REC rules, dates, exceptions, "
    "all conditions and ambiguous cross-references. Do not repair source citations. "
    "If evidence is insufficient, output ABSTAIN. Do not claim human adjudication. "
    "For each proposed field return a list of citations with chunk_id, "
    "start_char, end_char, exact_text. Offsets are absolute Unicode character "
    "offsets in the original frozen legal source; end_char is exclusive. "
    "Do not invent citations or confuse prompt-local positions with source offsets. "
    "If citations are unavailable, return status ABSTAIN."
)

def verify_evidence_against_source(query: PolicyQuery, source_text: str,
                                   evidence: Sequence[EvidenceSelection]) -> None:
    """Cross-check actual frozen source before prompt construction.

    String offsets are Python Unicode codepoint positions, end-exclusive.
    No unchecked source claims may be promoted as verified RAG context.
    """
    if sha256(source_text.encode("utf-8")).hexdigest()!=query.source_sha256:
        raise ValueError("Frozen official-source digest mismatch")
    for piece in evidence:
        if piece.source_id!=query.source_id or piece.source_sha256!=query.source_sha256:
            raise ValueError("Evidence source identity mismatch")
        if piece.end_char>len(source_text) or source_text[piece.start_char:piece.end_char]!=piece.text:
            raise ValueError("Evidence is not an exact frozen-source span")

def prepare_prompt(query: PolicyQuery, arm: str,
                   evidence: Sequence[EvidenceSelection] = (),
                   *, max_evidence_chars: int = 6500,
                   source_text: str | None = None) -> PreparedPrompt:
    if arm not in ARMS:
        raise ValueError("Unsupported experiment arm")
    if max_evidence_chars<1:
        raise ValueError("Invalid evidence budget")
    if arm=="DIRECT" and evidence:
        raise ValueError("Direct arm must not receive retrieved evidence")
    if arm!="DIRECT" and not evidence:
        raise ValueError("Retrieval arm requires evidence")
    if evidence:
        if source_text is None:
            raise ValueError("Retrieved evidence requires independently verified frozen source text")
        verify_evidence_against_source(query,source_text,evidence)
    ids=set()
    amount=0
    for piece in evidence:
        if (piece.source_id!=query.source_id or
            piece.source_sha256!=query.source_sha256):
            raise ValueError("Cross-source or cross-version evidence")
        if piece.chunk_id in ids:
            raise ValueError("Duplicate evidence chunk")
        ids.add(piece.chunk_id)
        amount+=len(piece.text)
    if amount>max_evidence_chars:
        raise ValueError("Evidence exceeds shared character budget; do not silently truncate clauses")
    passages="\n".join(
        f"[{v.chunk_id} | characters {v.start_char}:{v.end_char}]\n{v.text}"
        for v in evidence)
    # Source hash is metadata rather than a claimed visible primary-source quote.
    prompt=(POLICY_INSTRUCTION+"\n\n"+
            "Query: "+query.query+"\n\n"+
            ("Retrieved primary-source passages:\n"+passages if evidence else
             "No retrieved primary-source passages are provided. If unable to verify "
             "the requested legal claim, respond ABSTAIN.")+
            "\n\nRespond as a single JSON object only. Keys: status ('ABSTAIN' or 'DRAFT'), "
            "fields (object), per_field_evidence (object mapping every field to "
            "a list of {chunk_id,start_char,end_char,exact_text}), "
            "unresolved_dependencies (list). No Markdown fences.")
    return PreparedPrompt(query.query_id,arm,query.source_id,query.source_sha256,
                          sha256(prompt.encode("utf-8")).hexdigest(),prompt,
                          tuple(v.chunk_id for v in evidence),amount)

@dataclass(frozen=True)
class PredictionRecord:
    query_id: str
    arm: str
    prompt_sha256: str
    model_id: str
    provider_response_json: str
    run_id: str
    real_model_invoked: bool
    provenance: str = "EXTERNAL_UNADJUDICATED"

def validate_prediction(prompt: PreparedPrompt, record: PredictionRecord) -> dict:
    if (record.query_id!=prompt.query_id or record.arm!=prompt.arm
        or record.prompt_sha256!=prompt.prompt_sha256):
        raise ValueError("Response does not match prepared prompt identity/hash")
    if not record.model_id or not record.run_id or not record.real_model_invoked:
        raise ValueError("A genuine provider invocation and model/run provenance are required")
    if record.provenance!="EXTERNAL_UNADJUDICATED":
        raise ValueError("Cannot label predictions as Gold")
    try:
        obj=json.loads(record.provider_response_json)
    except json.JSONDecodeError as exc:
        raise ValueError("Invalid provider JSON response") from exc
    if not isinstance(obj,dict) or obj.get("status") not in {"ABSTAIN","DRAFT"}:
        raise ValueError("Missing structured ABSTAIN/DRAFT response status")
    if obj["status"]=="DRAFT" and not isinstance(obj.get("per_field_evidence"),dict):
        raise ValueError("Draft must contain field-by-field citation objects")
    return {
        "query_id":prompt.query_id, "arm":prompt.arm,
        "model_id":record.model_id,"run_id":record.run_id,
        "prompt_sha256":prompt.prompt_sha256,
        "status":"PROVIDER_OUTPUT_UNREVIEWED",
        "prediction_status":obj["status"],
        "human_gold":False,
        "compiler_eligible":False,
        "source_sha256":prompt.source_sha256,
        "evidence_ids":list(prompt.evidence_ids),
        "parsed_response":obj,
    }
