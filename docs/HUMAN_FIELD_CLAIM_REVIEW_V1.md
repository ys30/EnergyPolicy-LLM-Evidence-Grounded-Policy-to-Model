# Human field-claim adjudication v1 — independent A/B and no automatic Gold

**Status:** Workflow and empty templates implemented. **No actual human reviewer decisions, no adjudications, and no Gold.**

## Why this follows the RAG/semantic screen

Legal Policy-to-Model extraction fails if a quoted statute is genuine but the claim it is used to support is wrong. Therefore human reviewers assess the actual **claim + evidence set**, not merely whether the retrieved text exists.

Controlled field-level support labels:

- `SUPPORTED`: all necessary evidence supports the precise field claim, taking into account qualifications.
- `CONTRADICTED`: the evidence genuinely contradicts the proposed claim.
- `INSUFFICIENT_CONTEXT`: additional definitions, responsibility assignments, eligibility, or exceptions are needed.
- `SOURCE_AMBIGUITY`: source text/cross-references/version require clarification; do not silently correct.

The labels describe *human judgments*. The rule-based `field_semantic_screen.py` is an **AI/software risk triage** stage, not a human support classifier.

## Independent workflow and provenance

1. [`build_blind_claim_review_queue.py`](../scripts/build_blind_claim_review_queue.py) takes the existing 5-provision AI pilot **only for original identifiers, provision citations, frozen-source hash and offsets**. It deliberately **does not copy AI-recommended semantic types, percentage values, labels, explanatory notes or model-proposed interpretations**.
2. It produces **two separately packaged empty files**, `Reviewer_A_blank.json` and `Reviewer_B_blank.json`, with 5 provisions × 8 targeted fields = **40 blank review prompts each**. The task count is **not 40 verified legal propositions**.
3. Each reviewer independently checks the frozen primary source and required cross-references. Before seeing any other reviewer's output, each supplies their own extracted claim/value, relevant exact evidence spans, support label, rationale and reviewer identity; neither A nor B sees the AI draft during initial annotation.
4. When both are complete, [`claim_review.py`](../src/energy_policy_llm/claim_review.py) verifies frozen source hash, distinct A/B identities, correct reviewer slots and source spans. `agreement_summary()` reports descriptive exact agreement and disagreement IDs, always `gold_count=0`.
5. A **separate identified, human-attested adjudicator** resolves disagreements and formally confirms the final field-label and supporting source spans. `finalize_gold()` refuses missing independent reviews, empty rationales, mismatched reviewer IDs, unverified source hashes or invalid evidence spans. **Unanimous A/B agreement is not automatic adjudication.**

**Practical nuance:** The first queue is a *neutral extraction task*, not yet a complete claim-support decision. Human-produced candidate claims should be atomized and matched by identity before applying `HumanReview` to a shared claim text. Do not compute A/B agreement from incompatible propositions simply because they share the same original parent task.

## Downloading the blank templates from GitHub

Run [blank-human-review-queues](../.github/workflows/blank-human-review-queues.yml) (push already triggers it); download the artifact named `NM-five-provision-blind-human-review-A-B-blank` from the successful Actions run. Do not send Reviewer A's answers to Reviewer B or vice versa before the freeze.

The artifact contains only neutral tasks; original legal text is **not** embedded. Reviewers should independently open the frozen official-source text with SHA-256 `673f60931b4a2ba68c2de2c67601097bc292da8998536bdb38b3d014acfdea01` and preserve offsets exactly.

## Quality gates and next milestones

- Independently segment the 5 provisions into **atomic** legal propositions; a provision may contain multiple targets, exceptions, entity obligations or REC accounting duties.
- Freeze each propositional claim and its evidence before requesting support/contradiction labels on that claim.
- Keep `CONTRADICTED` separate from `INSUFFICIENT_CONTEXT`; missing a reference is not proof of contradiction.
- Predefine reviewer guidance on conflicts of interest, consensus policy, disagreements, review timing, and source versions.
- Extend to the 26 preliminary review tasks, **not** 26 already proven atomic claims, only after pilot quality is established.
- Use **human-adjudicated field-level Gold** for LLM/RAG comparison. Full legal-equivalence compilation requires a separately adjudicated legal-to-model mapping and actual model capabilities.

### Local test

```bash
python -m pip install -e .
python -m unittest tests.test_claim_review -v
python scripts/build_blind_claim_review_queue.py
```

All programmed reviewer / adjudicator examples inside unit tests are **synthetic, explicitly labeled test fixtures**. Human Gold count in actual research materials stays **0** until real independent decisions and adjudications are supplied.
