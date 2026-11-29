"""Audit neutral A/B annotation queues without fabricating review or Gold.

Validates structural integrity only. Frozen-source evidence verification is a
separate step requiring the actual source snapshot.
"""
from collections import Counter
from pathlib import Path
import argparse
import json

BLANK_FIELDS = {
    "extracted_claim": None,
    "field_value": None,
    "support_label": None,
    "supporting_spans": [],
    "rationale": None,
    "human_attested": False,
}
TASK_KEYS = (
    "task_id", "source_id", "source_sha256", "provision",
    "source_start_char", "source_end_char", "field_to_review",
    "instruction",
)


def audit_blank_queues(pilot: dict, a: dict, b: dict) -> dict:
    if pilot.get("gold_count") != 0 or pilot.get("source_id") != "NM_COOP_2025":
        raise ValueError("Expected unadjudicated official-law pilot")
    if not isinstance(pilot.get("records"), list) or not pilot["records"]:
        raise ValueError("Missing pilot provision records")
    from scripts.build_blind_claim_review_queue import FIELDS

    expected = {}
    for record in pilot["records"]:
        key = record["annotation_id"]
        if any(field not in record for field in ("provision", "start_char", "end_char")):
            raise ValueError("Missing provision metadata")
        if not (isinstance(record["start_char"], int)
                and isinstance(record["end_char"], int)
                and 0 <= record["start_char"] < record["end_char"]):
            raise ValueError("Invalid pilot provision bounds")
        for field in FIELDS:
            task_id = f"{key}:{field}"
            if task_id in expected:
                raise ValueError("Duplicate task identifier in pilot")
            expected[task_id] = (
                pilot["source_id"], pilot["source_sha256"],
                record["provision"], record["start_char"],
                record["end_char"], field,
            )

    by_slot = {}
    for slot, doc in (("A", a), ("B", b)):
        if doc.get("schema_version") != "blind_human_claim_review_v1":
            raise ValueError("Wrong queue schema")
        if (doc.get("source_id"), doc.get("source_sha256")) != (
                pilot["source_id"], pilot["source_sha256"]):
            raise ValueError("Source identity/version mismatch")
        if doc.get("reviewer_slot") != slot or doc.get("reviewer_id") is not None:
            raise ValueError("Reviewer identity/slot was populated or swapped")
        if doc.get("gold_count") != 0 or doc.get("status") != "UNFILLED_HUMAN_REVIEW":
            raise ValueError("Queue must remain unreviewed and non-gold")
        rows = doc.get("tasks")
        if not isinstance(rows, list):
            raise ValueError("Missing task list")
        ids = [t.get("task_id") for t in rows]
        if len(ids) != len(set(ids)) or set(ids) != set(expected):
            raise ValueError("Duplicate, omitted or unexpected review task")
        by_slot[slot] = {}
        for t in rows:
            if set(t) != set(TASK_KEYS) | set(BLANK_FIELDS):
                raise ValueError("Unexpected or missing key; possible AI draft leakage")
            for k, value in BLANK_FIELDS.items():
                if t[k] != value:
                    raise ValueError(f"Reviewer task is not neutral: {k}")
            k = t["task_id"]
            if (t["source_id"], t["source_sha256"], t["provision"],
                t["source_start_char"], t["source_end_char"],
                t["field_to_review"]) != expected[k]:
                raise ValueError("Review task metadata differs from frozen pilot")
            if not isinstance(t["instruction"], str) or not t["instruction"].strip():
                raise ValueError("Missing neutral review instruction")
            by_slot[slot][k] = {field: t[field] for field in TASK_KEYS}
    if by_slot["A"] != by_slot["B"]:
        raise ValueError("Two reviewers received different task instructions")
    return {
        "kind": "BLIND_QUEUE_STRUCTURAL_AUDIT_NOT_GOLD",
        "source_id": pilot["source_id"],
        "source_sha256": pilot["source_sha256"],
        "provision_count": len(pilot["records"]),
        "unique_field_tasks_per_reviewer": len(expected),
        "reviewer_slots": ["A", "B"],
        "neutral_queue_integrity": "PASS",
        "source_text_verified_by_this_audit": False,
        "real_human_reviews_completed": 0,
        "human_gold_count": 0,
        "note": "Tasks are provision-field prompts, not adjudicated atomic obligations.",
    }


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--pilot", type=Path,
                   default=Path("data/policies/nm_coop_five_clause_pilot_v1.json"))
    p.add_argument("--queue-dir", type=Path,
                   default=Path("outputs/blind_human_claim_review"))
    args = p.parse_args()
    pilot = json.loads(args.pilot.read_text(encoding="utf-8"))
    a, b = (json.loads((args.queue_dir / f"Reviewer_{s}_blank.json")
                       .read_text(encoding="utf-8")) for s in ("A", "B"))
    result = audit_blank_queues(pilot, a, b)
    dest = args.queue_dir / "blank_queue_integrity_audit.json"
    dest.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
