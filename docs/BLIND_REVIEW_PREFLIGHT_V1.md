# NM 2025 five-provision blind review preflight (2026-11-28)

**Status: code and blank queues only. Human review = 0; independently adjudicated Gold = 0.**

This milestone adds an integrity audit for the existing *two independent, unfilled*
reviewer packets. It does not claim that a human has checked an obligation, that
the official law snapshot has been revalidated by this new audit, or that any LLM
accuracy has been measured.

## Run

```bash
python -m pip install -e .
python -m unittest tests.test_claim_review tests.test_blind_queue_integrity -v
python scripts/build_blind_claim_review_queue.py
python scripts/audit_blind_review_queues.py
```

The audit writes
`outputs/blind_human_claim_review/blank_queue_integrity_audit.json`.
The GitHub workflow `blank-human-claim-review-queues` now runs both the
tests and the audit before publishing its artifact.

## Source and review protocol

- Pilot: `data/policies/nm_coop_five_clause_pilot_v1.json`.
- Five original provisions: 17.9.571.8(B), 8(D), 9(A), 10(A), 11(D).
- Each packet contains **40 blank provision × field tasks** (5 × 8), **not**
  40 identified atomic statutory obligations or 40 source-supported facts.
- Packets include source IDs, SHA-256, provision offsets and neutral reviewer
  instructions, but no model-suggested field values or labels.
- Auditor checks the exact task census, duplicate IDs, missing fields, A/B
  identity, matching instructions and absence of any filled review value.
- Auditor **does not** independently verify the bytes of the official source:
  that requires loading the frozen source text and checking all offsets/quotes.
- Reviewers independently consult complete frozen provisions **and cross-
  references**, identify and split atomic propositions, record source spans,
  field values, evidence support and rationales, then seal submissions without
  receiving the other reviewer's answers or the AI suggestions.
- A distinct human adjudicator resolves incompatible atomic claim definitions
  and evidence disagreements. Matching answers alone never create Gold.
- Actual benchmark metrics must wait for adjudicated claims, documented
  sampling/splits and a frozen model protocol. The five current diagnostic
  queries are provision-seeded, not held-out.

## Suggested human work order

1. **8(B)** — obligated actor, renewable share, year and retail-sales denominator.
2. **8(D)** — preserve conditional eligibility/reliability/affordability details.
3. **9(A)** — separately classify the zero-carbon metric and conditions.
4. **10(A)** — cost exception, currency-per-MWh threshold and annual decision logic.
5. **11(D)** — REC accounting, verbatim cross-references, ambiguity flags and
   dependencies; do **not** autocorrect the regulation's internal citations.

For each proposition distinguish legal-semantic validation from feasibility of
a corresponding PyPSA representation. Missing REC ownership or retail-sales
data cannot be silently replaced with generation share.

## Audit semantics

`neutral_queue_integrity=PASS` means only that prepared blank forms are
structurally consistent and unfilled. It is **not** source verification,
inter-reviewer agreement, human certification, label accuracy or permission to
compile the law into an executable PyPSA constraint.
