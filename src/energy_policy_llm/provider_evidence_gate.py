"""Provider-output grounding gate: exact citations, NOT legal entailment."""
from dataclasses import dataclass
from hashlib import sha256
from typing import Mapping, Any
from .llm_experiment_protocol import PreparedPrompt
from .legal_chunker import LegalChunk

@dataclass(frozen=True)
class GroundingResult:
    status: str
    errors: tuple[str,...]
    checked_field_count: int
    checked_citation_count: int
    human_gold: bool = False
    compiler_eligible: bool = False

def check_provider_grounding(prompt: PreparedPrompt, response: Mapping[str,Any],
                             source_text: str, chunks: list[LegalChunk]) -> GroundingResult:
    """Require DRAFT field -> list of source-exact citation objects.

    Citation keys: chunk_id, start_char, end_char, exact_text. Character
    offsets refer to original normalized source, not retrieved prompt.
    """
    if sha256(source_text.encode("utf-8")).hexdigest()!=prompt.source_sha256:
        return GroundingResult("REJECT",("SOURCE_DIGEST_MISMATCH",),0,0)
    if response.get("status")=="ABSTAIN":
        return GroundingResult("ABSTAIN",(),0,0)
    if response.get("status")!="DRAFT":
        return GroundingResult("REJECT",("INVALID_PREDICTION_STATUS",),0,0)
    fields=response.get("fields")
    citations=response.get("per_field_evidence")
    if not isinstance(fields,dict) or not fields:
        return GroundingResult("REJECT",("EMPTY_OR_INVALID_FIELDS",),0,0)
    if not isinstance(citations,dict):
        return GroundingResult("REJECT",("MISSING_FIELD_EVIDENCE",),len(fields),0)
    by_id={chunk.chunk_id:chunk for chunk in chunks
           if chunk.source_id==prompt.source_id and
              chunk.source_sha256==prompt.source_sha256 and
              chunk.chunk_id in prompt.evidence_ids}
    errors=[]
    if len(by_id)!=len(prompt.evidence_ids):
        errors.append("PROMPT_CHUNKS_NOT_IN_FROZEN_SOURCE")
    count=0
    for field_name in fields:
        entries=citations.get(field_name)
        if not isinstance(entries,list) or not entries:
            errors.append("MISSING_EVIDENCE:"+str(field_name))
            continue
        for entry in entries:
            count+=1
            if not isinstance(entry,dict):
                errors.append("INVALID_CITATION:"+str(field_name))
                continue
            chunk=by_id.get(entry.get("chunk_id"))
            if chunk is None:
                errors.append("CHUNK_NOT_RETRIEVED:"+str(field_name))
                continue
            start,end=entry.get("start_char"),entry.get("end_char")
            quote=entry.get("exact_text")
            if not (type(start) is int and type(end) is int and
                    chunk.start_char<=start<end<=chunk.end_char):
                errors.append("SPAN_OUT_OF_BOUNDS:"+str(field_name))
                continue
            if not isinstance(quote,str) or source_text[start:end]!=quote:
                errors.append("QUOTE_MISMATCH:"+str(field_name))
    if errors:
        return GroundingResult("REJECT",tuple(errors),len(fields),count)
    return GroundingResult("EXACT_EVIDENCE_MATCHED_SEMANTICS_UNREVIEWED",
                           (),len(fields),count)
