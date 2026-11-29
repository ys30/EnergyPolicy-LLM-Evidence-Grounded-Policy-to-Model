"""Validate provisional atomic obligations without treating AI drafts as Gold.

Atomization is a hypothesis-generation step. Source-grounded human confirmation
and separate adjudication are prerequisites for benchmark labels.
"""
from hashlib import sha256

ALLOWED_STATUS = {"AI_DRAFT_UNREVIEWED", "HUMAN_EXTRACTION_UNADJUDICATED"}
ALLOWED_LABELS = {
    "TARGET", "CONDITIONAL_TARGET", "DEFINITION", "ACCOUNTING",
    "ELIGIBILITY", "COST_EXCEPTION", "PERMISSION", "REPORTING", "OTHER"
}


def validate_atomic_claims(payload: dict, frozen_source: str) -> dict:
    if not isinstance(payload, dict) or payload.get("human_gold_count") != 0:
        raise ValueError("Atomic preparation cannot report human Gold")
    source_digest = sha256(frozen_source.encode("utf-8")).hexdigest()
    if payload.get("source_sha256") != source_digest:
        raise ValueError("Frozen source hash mismatch")
    records = payload.get("claims")
    if not isinstance(records, list):
        raise ValueError("Atomic claims must be a list")
    ids = set()
    for c in records:
        claim_id = c.get("atomic_claim_id")
        if not isinstance(claim_id, str) or not claim_id.strip() or claim_id in ids:
            raise ValueError("Missing or duplicate atomic claim ID")
        ids.add(claim_id)
        if c.get("status") not in ALLOWED_STATUS:
            raise ValueError("Cannot promote an unadjudicated atomic claim")
        if c.get("legal_semantic_type") not in ALLOWED_LABELS:
            raise ValueError("Unsupported legal semantic label")
        if c.get("human_gold") is not False or c.get("compiler_eligible") is not False:
            raise ValueError("Atomic draft is not Gold or executable law")
        spans = c.get("evidence_spans")
        if not isinstance(spans, list) or not spans:
            raise ValueError("Every atomic claim requires frozen-source evidence")
        for span in spans:
            start, end, quote = span.get("start_char"), span.get("end_char"), span.get("exact_text")
            if (not isinstance(start, int) or isinstance(start, bool)
                or not isinstance(end, int) or isinstance(end, bool)
                or not (0 <= start < end <= len(frozen_source))
                or frozen_source[start:end] != quote):
                raise ValueError("Invalid exact source evidence span")
        if not isinstance(c.get("claim_text"), str) or not c["claim_text"].strip():
            raise ValueError("Atomic claim text required")
        if not isinstance(c.get("parent_annotation_id"), str) or not c["parent_annotation_id"]:
            raise ValueError("Parent source review task required")
    return {
        "kind": "ATOMIC_DRAFT_SOURCE_VALIDATION_NOT_GOLD",
        "validated_atomic_drafts": len(records),
        "human_gold_count": 0,
        "compiler_executions": 0,
        "note": "Exact quotation does not establish entailment or completeness.",
    }
