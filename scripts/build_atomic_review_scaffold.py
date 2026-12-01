"""Create blank atomization tasks, with no AI-suggested claims or human attestations.

Provisions are review units, not automatically atomic legal obligations.
"""
import argparse
import json
from pathlib import Path


def make_atomic_review_scaffold(pilot: dict) -> dict:
    if pilot.get("source_id") != "NM_COOP_2025" or pilot.get("gold_count") != 0:
        raise ValueError("Expected non-gold NM source pilot")
    rows = pilot.get("records")
    if not isinstance(rows, list) or not rows:
        raise ValueError("Missing provisions")
    tasks = []
    ids = set()
    for row in rows:
        key = row["annotation_id"]
        if key in ids:
            raise ValueError("Duplicate parent annotation")
        ids.add(key)
        tasks.append({
            "parent_annotation_id": key,
            "provision": row["provision"],
            "source_start_char": row["start_char"],
            "source_end_char": row["end_char"],
            "instruction": "Independently split full governing text into atomic obligations, exceptions, permissions and definitions; inspect cross-references; cite exact frozen-source spans.",
            "human_identified_atomic_claims": [],
            "missing_obligations_checked": None,
            "cross_references_checked": None,
            "reviewer_id": None,
            "human_attested": False,
        })
    return {
        "schema_version": "atomic_review_blank_v1",
        "source_id": pilot["source_id"],
        "source_sha256": pilot["source_sha256"],
        "status": "UNFILLED_NEUTRAL_ATOMIZATION_TASKS",
        "gold_count": 0,
        "tasks": tasks,
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--pilot", type=Path, default=Path("data/policies/nm_coop_five_clause_pilot_v1.json"))
    p.add_argument("--output", type=Path,
                   default=Path("outputs/blind_human_claim_review/Atomic_Obligation_BLANK.json"))
    a = p.parse_args()
    scaffold = make_atomic_review_scaffold(json.loads(a.pilot.read_text(encoding="utf-8")))
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(scaffold, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    print(json.dumps({"tasks":len(scaffold["tasks"]), "gold_count":0, "status":scaffold["status"]}))


if __name__ == "__main__":
    main()
