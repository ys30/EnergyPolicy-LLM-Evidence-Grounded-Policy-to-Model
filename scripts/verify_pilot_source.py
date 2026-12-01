"""Verify a frozen official source snapshot against the five-provision review pilot.

This is source/version/offset verification, NOT semantic validation or Gold.
The script fails closed on re-captured versions that differ from the pilot.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path


def verify_pilot_source(pilot: dict, source: str, capture_entry: dict | None = None) -> dict:
    if not isinstance(pilot, dict) or pilot.get("gold_count") != 0:
        raise ValueError("Expected unadjudicated source pilot")
    if pilot.get("source_id") != "NM_COOP_2025":
        raise ValueError("Wrong source identity")
    digest = sha256(source.encode("utf-8")).hexdigest()
    if digest != pilot.get("source_sha256"):
        raise ValueError("PILOT_SOURCE_VERSION_DRIFT: frozen source differs from review metadata")
    if capture_entry is not None:
        if (capture_entry.get("source_id") != pilot["source_id"]
            or capture_entry.get("normalized_text_sha256") != digest):
            raise ValueError("Capture manifest source or digest mismatch")

    rows = pilot.get("records")
    if not isinstance(rows, list) or not rows:
        raise ValueError("Missing pilot provisions")
    ids = set()
    verified = []
    for r in rows:
        identifier = r.get("annotation_id")
        start, end = r.get("start_char"), r.get("end_char")
        if not isinstance(identifier, str) or not identifier or identifier in ids:
            raise ValueError("Duplicate or invalid pilot ID")
        ids.add(identifier)
        if (not isinstance(start, int) or isinstance(start, bool)
            or not isinstance(end, int) or isinstance(end, bool)
            or not 0 <= start < end <= len(source)):
            raise ValueError("Pilot evidence span out of bounds")
        excerpt = source[start:end]
        if not excerpt.strip():
            raise ValueError("Empty pilot evidence excerpt")
        if not isinstance(r.get("provision"), str) or not r["provision"]:
            raise ValueError("Missing provision label")
        # Only record the checked span and excerpt digest; do not assert that
        # substring membership proves clause boundaries or legal interpretation.
        verified.append({
            "annotation_id": identifier, "provision": r["provision"],
            "start_char": start, "end_char": end,
            "source_excerpt_sha256": sha256(excerpt.encode("utf-8")).hexdigest()
        })
    return {
        "kind": "FROZEN_PILOT_SOURCE_SPAN_AUDIT_NOT_GOLD",
        "source_id": pilot["source_id"],
        "source_sha256": digest,
        "verified_nonempty_offsets": len(verified),
        "offsets_within_verified_source": True,
        "semantic_clause_identity_verified": False,
        "legal_entailment_verified": False,
        "human_gold_count": 0,
        "spans": verified,
    }


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--pilot", type=Path,
                   default=Path("data/policies/nm_coop_five_clause_pilot_v1.json"))
    p.add_argument("--snapshot", type=Path,
                   default=Path("outputs/official_corpus/NM_COOP_2025.txt"))
    p.add_argument("--manifest", type=Path,
                   default=Path("outputs/official_corpus/capture_manifest.json"))
    p.add_argument("--output", type=Path,
                   default=Path("outputs/official_corpus/NM_COOP_2025.pilot_source_audit.json"))
    args = p.parse_args()
    pilot = json.loads(args.pilot.read_text(encoding="utf-8"))
    # Preserve exact bytes: the capture pipeline writes normalized UTF-8.
    blob = args.snapshot.read_bytes()
    source = blob.decode("utf-8")
    if source.encode("utf-8") != blob:
        raise ValueError("Snapshot must be exact normalized UTF-8")
    entry = None
    if args.manifest.exists():
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        matches = [x for x in manifest["sources"]
                   if x.get("source_id") == pilot["source_id"]]
        if len(matches) != 1:
            raise ValueError("Expected exactly one matching source manifest entry")
        entry = matches[0]
    result = verify_pilot_source(pilot, source, entry)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "spans"}, indent=2))


if __name__ == "__main__":
    main()
