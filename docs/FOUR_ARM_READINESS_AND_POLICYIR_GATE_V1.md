# Four-arm official-law readiness and guarded provider→PolicyIR — 2026-11-28

**Verification source:** actual completed [GitHub Actions run 46214815759](https://github.com/ys30/EnergyPolicy-LLM-Evidence-Grounded-Policy-to-Model/actions/runs/46214815759), with the downloaded run artifact `official_four_arms_prepared.json`. The data are **real frozen-law retrieval prompts and real semantic embeddings**, not LLM predictions or human labels.

## Audited readiness

| Arm | Prepared | Context-budget refusals |
|---|---:|---:|
| DIRECT | 5 | 0 |
| BM25 | 5 | 0 |
| HYBRID_RRF | 5 | 0 |
| STRUCTURE_AWARE | 4 | 1 |
| **Total** | **19** | **1** |

**Exact abstention:** `NM_COOP_2025:17.9.571.11:D` under `STRUCTURE_AWARE` expanded to three original-source chunks exceeding the shared **6,500-character** evidence budget. The same record carries a suspected original source cross-reference to `17.9.571.13`. **Do not truncate, silently omit qualifiers, relabel this as a retrieval failure, or claim 20 successful prompts.** It is an explicit **context-assembly abstention**, not human-adjudicated legal ambiguity or LLM refusal.

## Newly linked safeguards

- [four_arm_audit.py](../src/energy_policy_llm/four_arm_audit.py) produces an arm-wise readiness report from a real prepared manifest. It validates unique query-arm identities, all four arms for each question, abstention reasons and `human_gold_count=0`.
- The same module's `provider_triage()` treats actual provider responses as **unreviewed** and separately counts provider abstentions, source-grounding rejects, exact quote matches without legal entailment, and responses never returned. It rejects mismatched prompt hashes, duplicate identities and attempts to mark predictions as Gold/compiler eligible.
- [provider_policy_adapter.py](../src/energy_policy_llm/provider_policy_adapter.py) starts with exact-frozen-source citation checking, then invokes the conservative semantic screen through [rag_policy_bridge.py](../src/energy_policy_llm/rag_policy_bridge.py). A successful mapping yields **`UNVERIFIED_POLICY_IR_AI_DRAFT`** with `evidence_verified=False` and `human_adjudicated=False`. It **never** issues legal equivalence or automatically executes the policy constraint.
- [run_openai_four_arms.py](../scripts/run_openai_four_arms.py) now records both grounding and PolicyIR draft-bridge status, plus source/model provenance, for actual provider responses. A model must explicitly provide enough structured fields and exact quotes; unsupported fields, missing citations and unhandled multi-span claims result in `ABSTAIN`.
- [official-four-arm-real-llm.yml](../.github/workflows/official-four-arm-real-llm.yml) now audits readiness and runs new regression tests, and **requires an explicit API model ID** at manual dispatch rather than an unverified default.

## Scientific limitations

The Direct LLM arm has no retrieved passages and, by design, cannot pass the retrieved-source citation gate on a DRAFT. **Do not interpret this as lower model extraction accuracy:** the current protocol tests *grounding eligibility*, not a fair comparison of intrinsic model field-extraction performance. A rigorous future Direct baseline needs a clear, comparable no-retrieval document-input design or a separately defined closed-book objective. The current five questions are provision-seeded and not held-out. No fair cost/token-matched four-arm LLM accuracy result has been obtained.

No actual paid LLM call occurred in the automatically triggered workflow; **human Gold remains zero**. The downloaded artifact includes the original prompt text and frozen-law excerpts, so use it for controlled research, not as an adjudicated answer key.

## Reproduce

```bash
python -m unittest tests.test_four_arm_audit tests.test_provider_policy_adapter -v
python -m energy_policy_llm.four_arm_audit
```

The standalone audit requires the official prepared manifest from a successful run. The research next gate is independent field-level human adjudication and a model-provider run with manually approved API charges before any extraction-accuracy or downstream policy impact claims.
