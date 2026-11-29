"""Convert structured provider drafts to unverified PolicyIR via BOTH gates.

No auto-adjudication or legal-equivalent execution. This is an AI draft adapter,
not a legal semantic entailment classifier or a gold-label producer.
"""
from dataclasses import dataclass
from typing import Mapping, Any
from .llm_experiment_protocol import PreparedPrompt
from .legal_chunker import LegalChunk
from .provider_evidence_gate import check_provider_grounding
from .evidence_bundle import EvidenceBundle
from .field_evidence import FieldEvidence
from .rag_policy_bridge import ProposedPolicyFields, validate_proposed_policy, DraftBridgeResult

@dataclass(frozen=True)
class ProviderToIRResult:
    status: str
    reasons: tuple[str, ...]
    bridge: DraftBridgeResult | None = None
    human_gold: bool = False
    compiler_eligible: bool = False

def provider_draft_to_unverified_ir(
    prompt: PreparedPrompt, response: Mapping[str, Any],
    source_text: str, chunks: list[LegalChunk],
    *, source_ambiguities: tuple[str, ...] = (),
    unresolved_references: tuple[str, ...] = (),
) -> ProviderToIRResult:
    grounding=check_provider_grounding(prompt,response,source_text,chunks)
    if grounding.status=="ABSTAIN":
        return ProviderToIRResult("ABSTAIN",("PROVIDER_ABSTAIN",))
    if grounding.status!="EXACT_EVIDENCE_MATCHED_SEMANTICS_UNREVIEWED":
        return ProviderToIRResult("ABSTAIN",tuple(grounding.errors))
    fields=response.get("fields")
    references=response.get("per_field_evidence")
    if not isinstance(fields,dict) or not isinstance(references,dict):
        return ProviderToIRResult("ABSTAIN",("INVALID_FIELDS",))
    # Multiple sources per claim require future multi-span IR support. Do not
    # silently discard secondary definitions, conditions or exceptions.
    for name in fields:
        cites=references.get(name)
        if not isinstance(cites,list) or len(cites)!=1:
            return ProviderToIRResult("ABSTAIN",("MULTI_OR_MISSING_FIELD_SPANS:"+str(name),))
    required={"annotation_id","provision","legal_type","metric","entity_id",
              "year","target_fraction"}
    if not required.issubset(fields):
        return ProviderToIRResult("ABSTAIN",("MISSING_STRUCTURED_FIELDS:"+",".join(sorted(required-set(fields))),))
    if fields["annotation_id"]!=prompt.query_id:
        return ProviderToIRResult("ABSTAIN",("ANNOTATION_ID_MISMATCH",))
    by_id={c.chunk_id:c for c in chunks if c.chunk_id in prompt.evidence_ids
           and c.source_sha256==prompt.source_sha256 and c.source_id==prompt.source_id}
    bundle=EvidenceBundle(query=prompt.query_id,source_id=prompt.source_id,
        source_sha256=prompt.source_sha256,
        evidence_chunks=tuple(by_id[cid] for cid in prompt.evidence_ids if cid in by_id),
        retrieval_hits=prompt.evidence_ids,graph_expanded_chunks=(),
        unresolved_references=unresolved_references,
        source_ambiguities=source_ambiguities)
    citations=[]
    for name in fields:
        item=references[name][0]
        citations.append(FieldEvidence(name,str(fields[name]),item["chunk_id"],
            item["start_char"],item["end_char"],item["exact_text"]))
    try:
        candidate=ProposedPolicyFields(
            annotation_id=str(fields["annotation_id"]),
            provision=str(fields["provision"]),
            legal_type=str(fields["legal_type"]),
            metric=str(fields["metric"]),
            entity_id=str(fields["entity_id"]),
            year=fields["year"],
            target_fraction=fields["target_fraction"],
            condition_ids=tuple(fields.get("condition_ids",())),
            condition_operator=str(fields.get("condition_operator","NONE")),
            field_evidence=tuple(citations))
        bridge=validate_proposed_policy(source_text,bundle,candidate)
    except (TypeError,KeyError,ValueError) as exc:
        return ProviderToIRResult("ABSTAIN",("ADAPTER_SCHEMA:"+str(exc),))
    if bridge.status=="ABSTAIN":
        return ProviderToIRResult("ABSTAIN",bridge.reasons,bridge)
    if bridge.policy_ir is None or bridge.policy_ir.evidence_verified or bridge.policy_ir.human_adjudicated:
        raise AssertionError("Provider draft cannot become verified or human Gold")
    return ProviderToIRResult("UNVERIFIED_POLICY_IR_AI_DRAFT",
        bridge.reasons,bridge)
