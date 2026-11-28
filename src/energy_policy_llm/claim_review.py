"""Human-only field-claim review protocol; NEVER synthesize decisions or Gold.

A/B submissions are independent, withheld from each other until adjudication.
Agreement is descriptive only. Even unanimous agreement does not create Gold.
"""
from dataclasses import dataclass, asdict
from enum import Enum
from hashlib import sha256
from typing import Iterable

class SupportLabel(str, Enum):
    SUPPORTED = "SUPPORTED"
    CONTRADICTED = "CONTRADICTED"
    INSUFFICIENT_CONTEXT = "INSUFFICIENT_CONTEXT"
    SOURCE_AMBIGUITY = "SOURCE_AMBIGUITY"

@dataclass(frozen=True)
class ClaimTask:
    claim_id: str
    parent_annotation_id: str
    source_id: str
    source_sha256: str
    provision: str
    field_name: str
    proposed_value: str
    claim_text: str
    source_start_char: int
    source_end_char: int
    task_origin: str = "AI_DRAFT_UNREVIEWED"

    def __post_init__(self):
        if not all((self.claim_id,self.parent_annotation_id,self.source_id,
                    self.provision,self.field_name,self.claim_text)):
            raise ValueError("Claim identity, field and claim text are required")
        if len(self.source_sha256) != 64 or any(c not in "0123456789abcdef" for c in self.source_sha256.lower()):
            raise ValueError("Invalid source SHA-256")
        if not 0 <= self.source_start_char < self.source_end_char:
            raise ValueError("Invalid source bounds")
        if self.task_origin != "AI_DRAFT_UNREVIEWED":
            raise ValueError("Source tasks cannot claim human Gold")

@dataclass(frozen=True)
class HumanReview:
    claim_id: str
    reviewer_slot: str
    reviewer_id: str
    support_label: SupportLabel
    supporting_spans: tuple[tuple[int,int], ...]
    rationale: str
    independently_completed: bool
    human_attested: bool

    def __post_init__(self):
        if self.reviewer_slot not in ("A","B"):
            raise ValueError("Reviewer slot must be A or B")
        if not self.reviewer_id or not self.rationale.strip():
            raise ValueError("Human reviewer identifier and rationale are required")
        if not self.independently_completed or not self.human_attested:
            raise ValueError("Cannot use an unconfirmed or machine-prefilled human decision")
        if self.support_label == SupportLabel.SUPPORTED and not self.supporting_spans:
            raise ValueError("SUPPORTED requires at least one cited source span")

@dataclass(frozen=True)
class HumanAdjudication:
    claim_id: str
    adjudicator_id: str
    final_label: SupportLabel
    final_spans: tuple[tuple[int,int], ...]
    rationale: str
    human_attested: bool
    reviewer_a_id: str
    reviewer_b_id: str

    def __post_init__(self):
        if not self.adjudicator_id or not self.rationale.strip() or not self.human_attested:
            raise ValueError("Gold requires identified human adjudicator, rationale and attestation")
        if not self.reviewer_a_id or not self.reviewer_b_id or self.reviewer_a_id == self.reviewer_b_id:
            raise ValueError("Gold requires two distinct reviewer identities")
        if self.adjudicator_id in {self.reviewer_a_id, self.reviewer_b_id}:
            raise ValueError("Adjudicator must be separate from A/B reviewers")
        if self.final_label == SupportLabel.SUPPORTED and not self.final_spans:
            raise ValueError("SUPPORTED gold requires evidence spans")

def verify_source_task(task: ClaimTask, source: str) -> None:
    if sha256(source.encode("utf-8")).hexdigest() != task.source_sha256:
        raise ValueError("Source snapshot hash mismatch")
    if task.source_end_char > len(source):
        raise ValueError("Claim span exceeds frozen source")
    if not source[task.source_start_char:task.source_end_char].strip():
        raise ValueError("Empty source evidence")

def verify_spans(spans: Iterable[tuple[int,int]], source: str, task: ClaimTask) -> None:
    for start,end in spans:
        if not (isinstance(start,int) and isinstance(end,int)
                and 0 <= start < end <= len(source)):
            raise ValueError("Evidence span outside frozen source")
        # Cross-references may live outside primary clause; all spans are permitted
        # only when drawn from the same frozen, checked source document.
        if not source[start:end].strip():
            raise ValueError("Empty cited evidence span")

def verify_reviews(task: ClaimTask, source: str, a: HumanReview, b: HumanReview) -> None:
    verify_source_task(task,source)
    if (a.claim_id != task.claim_id or b.claim_id != task.claim_id
        or a.reviewer_slot != "A" or b.reviewer_slot != "B"):
        raise ValueError("Review claim and reviewer-slot mismatch")
    if a.reviewer_id == b.reviewer_id:
        raise ValueError("Independent A/B reviewers must be distinct humans")
    verify_spans(a.supporting_spans,source,task)
    verify_spans(b.supporting_spans,source,task)

def agreement_summary(a: list[HumanReview], b: list[HumanReview]) -> dict:
    """Descriptive raw agreement; no agreement value is Gold or legal truth."""
    left={r.claim_id:r for r in a}
    right={r.claim_id:r for r in b}
    if len(left)!=len(a) or len(right)!=len(b):
        raise ValueError("Duplicate claim review")
    if set(left)!=set(right) or not left:
        raise ValueError("A/B claim sets must be complete and identical")
    for key in left:
        if left[key].reviewer_slot != "A" or right[key].reviewer_slot != "B":
            raise ValueError("Reviewer slots mismatched")
        if left[key].reviewer_id == right[key].reviewer_id:
            raise ValueError("Reviewers must be independent")
    both=sum(left[k].support_label==right[k].support_label for k in left)
    disagreements=sorted(k for k in left if left[k].support_label!=right[k].support_label)
    return {"claim_count":len(left),"exact_agreement_count":both,
            "raw_agreement":both/len(left),"disagreement_ids":disagreements,
            "gold_count":0,"note":"Agreement alone is not adjudication"}

def finalize_gold(task: ClaimTask, source: str, a: HumanReview,
                  b: HumanReview, adjudication: HumanAdjudication) -> dict:
    """Only an independently human-attested adjudication creates final review record."""
    verify_reviews(task,source,a,b)
    if adjudication.claim_id != task.claim_id:
        raise ValueError("Adjudication claim mismatch")
    if (adjudication.reviewer_a_id,adjudication.reviewer_b_id) != (a.reviewer_id,b.reviewer_id):
        raise ValueError("Review identities do not match adjudication")
    verify_spans(adjudication.final_spans,source,task)
    return {"record_kind":"HUMAN_ADJUDICATED_CLAIM_ONLY",
            "task":asdict(task),"reviewer_a":asdict(a),"reviewer_b":asdict(b),
            "adjudication":asdict(adjudication),
            "human_gold":True,
            "scope_warning":"Field claim Gold is not full statute compliance or executable PolicyIR"}
