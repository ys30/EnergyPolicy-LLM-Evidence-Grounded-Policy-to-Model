# Policy-to-Model Error Propagation — guarded synthetic integration v1

**Status:** deterministic scenario-generation and CI-backed integration experiment, not a trained LLM evaluation, not adjudicated human policy Gold, not a regulatory compliance engine.

## Research objective

Separate three failure layers: (1) unsupported or mistaken semantic extraction, (2) unsafe conversion to executable mathematical constraints, and (3) resulting changes to dispatch objective or the independent illustrative REC-accounting outcome. Until independent human judgments and real LLM responses exist, every error scenario is **manually authored as a synthetic counterexample**, never a measured model error frequency.

## Seven fully synthetic cases

| ID | Error family | Compiler expected | PyPSA action |
|---|---|---|---|
| E00 | Unverified retail-sales legal source | `ABSTAIN` | No solve dispatched for case |
| E01 | Retail-sales/REC denominator substituted by local generation | `SCENARIO_PROXY` (only `allow_proxy=True`) | Run explicitly nonlegal 50% generation proxy |
| E02 | Wrong policy percentage | `ABSTAIN` | Field evidence gate must refuse unsupported percentage; no solve |
| E03 | Missing retail sales and REC ledger | `ABSTAIN` | No solve |
| E04 | Conditional 2050 goal not independently interpreted | `ABSTAIN` | No solve |
| E05 | Unresolved source cross-reference ambiguity | `ABSTAIN` | No solve, even when proxy requested |
| E06 | Entity in claim absent from model profile | `ABSTAIN` | No solve |

**Important separation:** all rules are synthetic and `SOURCE='a'*64`, not official New Mexico evidence. E01 sets `evidence_verified=True` only to exercise a **specific synthetic compiler branch**, *not* to assert human legal review. It is never marked `human_adjudicated`, and `legal_equivalence=False` is enforced. The complete project RAG-to-IR pipeline keeps evidence flags unverified pending adjudication, so it cannot automatically dispatch E01. The solver experiment is an explicitly enabled illustration.

## Linked actual solver result (when optional workflow succeeds)

The model calls `run_comparison()` from the existing [PyPSA integration](../src/energy_policy_llm/pypsa_synthetic_experiment.py) for a one-bus, four-hour, non-intermittent, fabricated dispatch-only system. The existing independently solved baseline has 0 MWh renewable, 100 MWh fossil, toy marginal dispatch cost 1,000; the opt-in 50% local-generation proxy has 50/50 MWh and dispatch cost 2,500. Independently assumed toy REC retirement leaves 5 MWh shortfall in **both** cases. These previously verified results are synthetic and not actual cost/compliance impacts of NM regulation.

**Only E01 is linked to this known solver configuration.** E00, E02–E06 are compiler safety examples, not numerical PyPSA runs; do not present uncomputed dispatch costs for them.

## Reproducibility

```bash
python -m pip install -e .
python -m unittest tests.test_error_propagation -v
python scripts/run_error_propagation.py
# Optional actual two-model solver:
python -m pip install 'pypsa==1.4.0' 'highspy>=1.11,<2'
python scripts/run_error_propagation.py --with-pypsa
```

The [pypsa-synthetic-integration workflow](../.github/workflows/pypsa-synthetic-integration.yml) now archives the solver experiment JSON and error-matrix JSON together. Output counts are **guardrail decisions on selected synthetic inputs**, not formal safety recall, sensitivity, specificity or error-distribution estimates.

## Next research gate

1. Freeze an independently adjudicated claim/evidence corpus, including *relevance sets* for retrieval.
2. Run genuine Direct LLM, BM25 RAG, Hybrid RAG and Structure-Aware RAG predictions on a held-out policy-family split. Keep inference costs, prompts and context budgets documented.
3. Audit semantic labels, cross-reference dependencies, overconfident unsupported translations and abstention calibration.
4. Map appropriately reviewed claims to a well-defined legal obligation and capability-gated accounting profile (not a plain local generation share).
5. Run matched PyPSA scenarios for *actual prediction-error classes* and report objective, feasibility and solution differences along with uncertainty and cases that abstained. Never interpret synthetic policy rules as applicable NM law.
