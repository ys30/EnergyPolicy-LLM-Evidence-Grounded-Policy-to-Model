# Provider quotation gate and official four-arm repair — 2026-11-28

**Scope:** code integration and validation only; real paid OpenAI inference is **not** activated in push CI. Human Gold remains zero.

## Diagnosis

Official four-arm workflow run [46209024404](https://github.com/ys30/EnergyPolicy-LLM-Evidence-Grounded-Policy-to-Model/actions/runs/46209024404) passed installation and official-source audit, then failed in the prompt-preparation step with `ModuleNotFoundError: No module named 'scripts'`. The directly executed script cannot import `scripts.run_official_hybrid_rag` as a top-level module in that runner context. Updated `prepare_official_four_arms.py` to use `from run_official_hybrid_rag import PROBES`. This is a packaging/import repair, **not** a successful LLM experiment.

## New model-output gate

[`provider_evidence_gate.py`](../src/energy_policy_llm/provider_evidence_gate.py) validates provider DRAFT citations against:

1. A source document matching the frozen normalized UTF-8 SHA-256.
2. Chunk IDs *actually supplied to that same prediction arm* in its recorded prompt.
3. Original-source absolute Unicode character offsets, end-exclusive.
4. Verbatim original-source quotations.
5. Nonempty citations for **each** emitted field.

Rejections include `SOURCE_DIGEST_MISMATCH`, `MISSING_EVIDENCE`, `CHUNK_NOT_RETRIEVED`, `SPAN_OUT_OF_BOUNDS`, and `QUOTE_MISMATCH`. The direct LLM arm receives no retrieved citations; a made-up chunk ID cannot pass.

The [real provider runner](../scripts/run_openai_four_arms.py) now loads each captured frozen law source and checks its digest against the prepared experimental manifest before any provider call, then runs this gate on each parsed DRAFT. Provider output remains explicitly **unreviewed, not compiler-eligible, not human Gold**. Exact quote matching does not establish legal semantic entailment.

The fixed policy instruction now requires `per_field_evidence` entries to contain `chunk_id`, `start_char`, `end_char` and `exact_text`, where offsets are absolute positions in the frozen source text, not the prompt.

## What remains

- Verify the restarted official four-arm workflow reaches and uploads the 20-arm manifest. It may produce context-budget abstentions, which must be counted, not hidden.
- Real provider use requires a separately configured `OPENAI_API_KEY`, explicit manual `execute_paid_api=true`, and an accessible model ID. Push CI makes **0 paid LLM calls**.
- Need independent A/B adjudicated support labels, a semantic entailment evaluation and held-out questions before any accuracy or legal equivalence claims.
