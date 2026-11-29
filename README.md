# EnergyPolicy-LLM: Evidence-grounded Policy-to-Model

**Status (updated 2026-11-25):** official-source extraction and a ChatGPT-assisted annotation pilot are underway; **not** validated legal compliance, an adjudicated gold benchmark, or a published study.

## Annotation pilot — ChatGPT-assisted prefill (2026-11-24 source queue; 2026-11-26 Excel prefill; review ongoing)

**Date clarification:** November 24 refers to completion of the first source-grounded section review queue; November 26 refers to the subsequent Excel AI field prefill. A separate AI-assisted verification of the 2025 rule was supplied on November 27. These are distinct milestones, **not** independently recorded model API runs.\n\n**What was actually done:** An OpenAI **ChatGPT conversational assistant** was used to help pre-fill candidate policy-obligation fields for **14 initial review tasks** in a working Excel annotation workbook for New Mexico's **2025 distribution-cooperative regulation, 17.9.571 NMAC**. The assistant worked from the source-grounded section review context (14 identified sections and 167 deterministic keyword-candidate lines) to suggest items such as target fraction/date, obligated entity, compliance denominator, REC considerations, exceptions, and preliminary model-mapping decisions. These are **AI-assisted draft annotations, not independently verified LLM predictions or adjudicated gold labels**. The workbook has not been deposited as a versioned GitHub research artifact.

**Model provenance:** The prefill was produced in an OpenAI ChatGPT chat session, **not** by this repository's API pipeline. The **exact backend model ID/version and a reproducible prompt/run log were not recorded** for that session; consequently, assigning a specific GPT model/version would be unsupported. This limitation will be rectified for future formal model runs by preserving model ID, prompt hash, raw outputs and timestamps.

**Progress:** The researcher reports having checked the **2025 rule against the source file**; structured field-level annotation and independent second-reviewer adjudication are **still in progress**. The current independently adjudicated **gold-standard count is 0**. The **14** rows are review tasks/AI-prefilled suggestions, **not** 14 externally executed benchmark calls. The **167** source candidates are regex-extracted text lines, not LLM-generated obligations.

**Important distinction:** The phrase *"used an LLM to pre-fill candidate obligations"* refers to the **manual, ChatGPT-assisted annotation preparation** above. Earlier README statements saying **"no LLM experiments yet"** refer specifically to the absence of **scripted, model-versioned, repeatable LLM/RAG benchmarking and accuracy measurements**. No direct-LLM-vs-RAG comparison, measured LLM accuracy, or empirical PyPSA impact result is claimed.

Related files: [official corpus verification](docs/SECTION_REVIEW_AUDIT_2026-11-24.md) · [annotation research protocol](docs/V03_ANNOTATION_PROTOCOL.md) · [future model output schema](docs/V12_LLM_PREDICTION_HANDOFF.md).

### Annotation correction and PyPSA mapping protocol (2026-11-27)

A follow-up AI review against the frozen NM 2025 statute found **one substantive draft field error** and several correction items: the denominator in NM25-007 must be blank because 17.9.571.8(A) has no standalone ratio; NM25-012 and NM25-014 draft evidence spans must end at **7857** and **10357**, excluding rule-history notes; 8(F)(2) introduces generation-and-transmission-cooperative supply responsibility; 8(F)(1) assigns *renewable energy* rather than a REC; 8(F)(3) is passive voice and does not establish the verifying actor; and the reasonable-cost threshold is a currency/MWh rule, **not** a renewable-share numerator or denominator. The cost test is determined annually by the cooperative, with a separate voluntary higher-cost permission. The definition of plan year alone does not establish a filing window.

**Annotation protocol:** ChatGPT/AI draft judgments should live in a separate `AI_suggestions` sheet. Reviewer A and Reviewer B must independently review a blinded copy, then a real adjudicator must decide final JSON, mapping labels and reasons; do not present copied AI judgments as two independent reviewers. The user's reviewed Excel is a local, uncommitted artifact and the formal **human-adjudicated gold count remains 0**.

**Research mapping:** Separate `legal_semantic_type` (TARGET, DEFINITION, ACCOUNTING, ELIGIBILITY, CONDITIONAL_TARGET, COST_EXCEPTION, PERMISSION, REPORTING), `compilation_role` (ENTITY_MAPPING, PARAMETER, ACCOUNTING_CONSTRAINT, ELIGIBILITY_RULE, CONDITIONAL_LOGIC, REPORTING_ONLY) and `executability` (LEGAL_CONSTRAINT, SCENARIO_PROXY, ABSTAIN / unresolved) rather than applying ABSTAIN to all nonpercentage definitions. Validate model entities, annual retail-sales denominator, REC ownership/retirement/banking, costs and conditions before compiling to PyPSA. The 14 rows are **pilot review tasks, not a sufficient training dataset**.

**Coverage gaps:** 17.9.571.9 (conditional 2050 **100% zero-carbon** standard), 17.9.571.11 (REC ownership, transfers, four-year carry-forward and record retention) and 17.9.571.13 (annual report by **April 30**, reporting fields) require additional review. Initial follow-up queue has 12 topic-level tasks; many require decomposition into atomic obligations. Potential inconsistent internal references in 17.9.571.11(D)/(H) to 17.9.571.13 subsections are flagged as **source ambiguities**, not silently corrected. All new tasks remain AI-prepared and unadjudicated.

## Annotation Codebook v1.3 — Dual LLM + Human Verification (2026-11-27)

The [annotation codebook v1.3](docs/POLICY_TO_PYPSA_ANNOTATION_CODEBOOK_V1.md) specifies two independent tracks: conventional legal/compliance annotation, and a concrete PyPSA input/compilation review. It defines source evidence, normalized legal fields, controlled labels, blinded reviewer/adjudicator workflows, typed intermediate representation, model profiles, source-to-variable bindings, external REC/retail-sales accounting, Linopy compilation routes, and pre-solve/post-solve validation gates. It includes worked source-grounded examples for NM 2025 17.9.571.8–.13 and the annotation status/quality gates. A [literature-grounded v1.2 extension](docs/POLICY_TO_PYPSA_ANNOTATION_CODEBOOK_V1.md#11-literature-grounded-amendments-v12-2026-11-27) adds actor/beneficiary/antecedent/consequent slots, evidence entailment, field-wise agreement, explicit PyPSA-USA RPS/REC-zone baselines, and distinction between aggregate policy proxies and verified certificate ledgers.

**Status:** codebook **proposed (v1.3), with a new dual-LLM comparison and non-gold human-review validation utility but not yet a complete runtime compiler** as the full Python schema/compiler and not yet human adjudicated; 14 original + 12 additional topic-level review tasks are **not 26 gold obligations**. The independently adjudicated gold count remains **0**. Current `schema.py`/`compiler.py` implement a narrower proof-of-concept; actual REC ledger and PyPSA integration are future implementation work.

### Two-AI / one-human pilot protocol (2026-11-27)

**Protocol:** `DUAL_LLM_SINGLE_HUMAN_VERIFICATION`. Two independently executed and model-versioned LLM annotations are compared using [source-checked tooling](src/energy_policy_llm/dual_llm_review.py) and [CLI](scripts/compare_dual_llm_annotations.py). A single real human must inspect **every** record, the full governing source context, missing obligations, and all field/evidence differences. Model agreement **never** automatically promotes a record to a gold label.

Statuses are `AI_AGREED`/`AI_DISAGREED` for AI-only comparison, `HUMAN_VERIFIED` for explicitly signed single-human review, and `EXPERT_REVIEW_REQUIRED` for unresolved matters. The existing [two-independent-human gold gate](src/energy_policy_llm/annotations.py) stays unchanged; `human_verified_reference_count` and `independently_adjudicated_gold_count` are separate. **Current real human-verified count = 0; independent gold count = 0; no two real model inference runs have been executed by these new utilities.** Synthetic unit tests do not count as annotation experiments. Details: [Codebook v1.3 §12](docs/POLICY_TO_PYPSA_ANNOTATION_CODEBOOK_V1.md#12-approved-alternative-pilot-protocol-two-independent-llms--one-human-v13).

## Five-clause Codebook pilot — source-checked AI drafts (2026-11-27)

[Five-clause pilot report](docs/FIVE_CLAUSE_ANNOTATION_PILOT_V1.md) · [versioned AI pilot records](data/policies/nm_coop_five_clause_pilot_v1.json). Five sections of frozen NM cooperative law — **8(B), 8(D), 9(A), 10(A), 11(D)** — have verified exact char offsets and Codebook-v1 semantic tags. The pilot separates source-cited legal extraction, model-specific executability and incomplete/ambiguous cross-references. All 5 remain **AI suggestions, not two independently annotated records**; `gold_count=0`. No PyPSA solve or empirical LLM benchmark is claimed. The review workbook was delivered separately in the conversation; source snapshots remain an expiring GitHub Actions artifact rather than committed full text.

## Compiler v2 — synthetic model-capability gate (2026-11-27)

Implemented [ModelProfile](src/energy_policy_llm/model_profile.py), [PolicyIR](src/energy_policy_llm/policy_ir.py) and a [fail-closed compiler v2](src/energy_policy_llm/compiler_v2.py), plus [synthetic regression tests](tests/test_policy_to_model_v2.py), a [runnable synthetic demo](scripts/demo_compiler_v2.py) and [documentation](docs/POLICY_COMPILER_V2_SYNTHETIC_PILOT.md). The model-profile capabilities explicitly distinguish retail sales and REC tracking from local generation; an illustrative generation-share proxy requires explicit opt-in. Conditional legal rules and unverified/ambiguous evidence cannot silently become executable constraints. **The output is a compilation plan only; no PyPSA solve, legal-equivalent model, human-gold annotation or formal LLM experiment has been completed.**

Run `python scripts/demo_compiler_v2.py` after installation.

## Synthetic REC ledger and PyPSA data boundary (2026-11-27)

Added [illustrative REC accounting](src/energy_policy_llm/rec_accounting.py), [model-export contract](src/energy_policy_llm/pypsa_data_contract.py), [safety regression tests](tests/test_rec_accounting_and_data_contract.py), [runnable synthetic example](scripts/demo_rec_accounting.py), and [limitations/runbook](docs/REC_ACCOUNTING_DATA_CONTRACT_V1.md). The synthetic example deliberately shows **70% local renewable generation and a separate 5 MWh REC/retail-sales shortfall**; the figures are fabricated tests, not statutory compliance or empirical results. Duplicate certificate IDs are refused; owner, vintage, retirement year and eligibility are explicit. There is **no PyPSA solve, no genuine REC transaction integration, no human gold and no LLM benchmark** at this stage.

Run `python scripts/demo_rec_accounting.py` after installing the project.

## Optional real PyPSA solver integration — synthetic inputs (2026-11-28)

[Small 4-hour PyPSA + HiGHS experiment](src/energy_policy_llm/pypsa_synthetic_experiment.py) · [reproduction guide](docs/PYPSA_SYNTHETIC_SOLVER_INTEGRATION_V1.md) · [integration workflow](.github/workflows/pypsa-synthetic-integration.yml). The independent workflow installs `pypsa==1.4.0` and HiGHS, then attempts two **actual** network optimizations: unconstrained fossil dispatch and an explicitly nonlegal 50% local-renewable-generation proxy. A separate synthetic REC ledger evaluates an independent 5 MWh illustrative shortfall. Until this integration workflow reports success, values in the guide are **expected fixture values only**, not verified solver output. The synthetic system is not an NM legal compliance model and does not imply validated policy impacts or human Gold.

## Legal RAG v1 + PyPSA solver CI repair (2026-11-28)

**Verified PyPSA fix:** The original [integration run](https://github.com/ys30/EnergyPolicy-LLM-Evidence-Grounded-Policy-to-Model/actions/runs/46121128489) failed because PyPSA 1.4.0 / linopy uses the `name` dimension, not `Generator`, for the dispatch variable. After correction, [integration run 46123194124](https://github.com/ys30/EnergyPolicy-LLM-Evidence-Grounded-Policy-to-Model/actions/runs/46123194124) **succeeded** with actual HiGHS optimal solves: synthetic baseline cost 1000 vs nonlegal local generation proxy cost 2500; independent hypothetical REC shortfall remains 5 MWh in both. **These are simulated fixtures, not real NM policy effects or verified legal compliance.**

**New Legal RAG v1:** [architecture and runbook](docs/LEGAL_RAG_V1.md) · [source-anchored chunker](src/energy_policy_llm/legal_chunker.py) · [lexical reference graph](src/energy_policy_llm/reference_graph.py) · [BM25 retriever](src/energy_policy_llm/retrievers.py) · [evidence bundle](src/energy_policy_llm/evidence_bundle.py) · [guarded retrieval metrics](src/energy_policy_llm/rag_evaluation.py). The [official source capture workflow](.github/workflows/capture-official-corpus.yml) now invokes `scripts/audit_official_rag.py` and uploads a RAG audit when successful. **RAG CI verification is pending**; no embedding/vector/hybrid or LLM experiments have been executed, and no human Gold corpus exists.

## Hybrid RAG v1.1 — optional embeddings + source-bound field evidence (2026-11-28)

Added [RRF hybrid retrieval](src/energy_policy_llm/hybrid_retrieval.py) and [field-level source evidence validation](src/energy_policy_llm/field_evidence.py), with [regression tests](tests/test_hybrid_field_evidence.py) and a [reproducibility guide](docs/HYBRID_RAG_FIELD_EVIDENCE_V11.md). BM25 works without external models; actual semantic embeddings require a selected, logged optional encoder. Mocked vectors in tests validate fusion mechanics **only**—they are not real semantic retrieval benchmark results. Citation checks enforce frozen-source SHA, exact character spans and membership in retrieved evidence; passing a quote check is **not** legal semantic adjudication. The human gold count remains 0.

## Official real-embedding retrieval pilot — model revision resolved at run time (2026-11-28)

The [real-embedding GitHub Actions workflow](.github/workflows/hybrid-rag-real-embeddings.yml) now installs a genuine sentence-transformer, resolves its immutable Hugging Face revision, captures official NM statutes and writes a [four-arm diagnostic](scripts/run_official_hybrid_rag.py): BM25, embedding-only, hybrid RRF and BM25 with structure-aware evidence expansion. See [experiment protocol](docs/HYBRID_RAG_REAL_ENCODER_PILOT.md). Five preselected provision probes are **AI-seeded smoke checks, not human relevance gold**. Provenance reports model revision, exact source SHA and ranked chunk IDs. These runs require model download and network access; **no results should be claimed until a workflow succeeds and its JSON artifact is inspected**. The source-independent [retrieval regression suite](tests/test_hybrid_field_evidence.py) checks the semantic-only arm separately. Human Gold = 0; no LLM prediction benchmark or legal-compliance effects are claimed.

## Real Embedding result + evidence-to-PolicyIR bridge (2026-11-28)

**Verified:** [real encoder workflow 46169063494](https://github.com/ys30/EnergyPolicy-LLM-Evidence-Grounded-Policy-to-Model/actions/runs/46169063494) succeeded with sentence-transformers/all-MiniLM-L6-v2 at immutable revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`. Five preselected provision-derived queries each found their target in top-five results for BM25, embedding-only, hybrid RRF and BM25 structural evidence expansion (**5/5 for each; AI-seeded diagnostics, NOT formal retrieval accuracy, NOT human Gold**). Added [RAG → PolicyIR evidence boundary](src/energy_policy_llm/rag_policy_bridge.py), [regression tests](tests/test_rag_policy_bridge.py) and [runbook](docs/RAG_TO_POLICY_IR_BRIDGE_V1.md). The bridge checks exact field citations and frozen source, but **does not validate semantic entailment**; it explicitly emits AI Draft / unverified `PolicyIR` and cannot create adjudicated or executable legal rules. Formal RAG-vs-LLM comparison remains unrun. Gold = 0.

## Field-level legal semantic risk screening (2026-11-28)

Implemented [conservative semantic field checks](src/energy_policy_llm/field_semantic_screen.py) and integrated them into the [RAG → PolicyIR bridge](src/energy_policy_llm/rag_policy_bridge.py), with [regression tests](tests/test_field_semantic_screen.py) and [protocol/limitations](docs/LEGAL_FIELD_SEMANTIC_SCREEN_V1.md). Exact field quotation **does not imply legal entailment**. The bridge now refuses claims where a cited snippet mentions only a location rather than the claimed cooperative type, mismatches a target fraction/year, confuses retail sales with local generation or fails to cite all necessary 2050 conditions. Suspect 11(D) → 13(E) cross references remain flagged rather than rewritten. Passing these **limited heuristic checks never turns an AI draft into Gold or sets evidence_verified=True**; independent human adjudication remains absent (**gold=0**). New CI status must be checked before claiming test success.

## Human claim-level Gold preparation — neutral independent A/B (2026-11-28)

Added [human claim-review protocol](src/energy_policy_llm/claim_review.py), [blank five-provision A/B field queues](scripts/build_blind_claim_review_queue.py), [independent CI workflow](.github/workflows/blank-human-review-queues.yml), [tests](tests/test_claim_review.py) and [annotation handbook](docs/HUMAN_FIELD_CLAIM_REVIEW_V1.md). Each reviewer gets 5 original provisions × 8 **blank field-review tasks** = 40 prompts, **not** 40 verified obligations. Queues do not copy the previous AI pilot's percentages, labels, interpretations or review notes. Reviewer identities, source digests, evidence spans, independent A/B decisions, disagreement reports and a separate human-attested adjudication gate are modeled. **No real human reviews or Gold have been supplied, so Gold=0.** Synthetic reviewer decisions in unit tests are never real research evidence. CI status must be verified independently before claiming the new workflow succeeded.

## Synthetic policy-error propagation → optional real PyPSA (2026-11-28)

Added a [seven-case deterministic policy-error matrix](src/energy_policy_llm/error_propagation.py), [safety regression tests](tests/test_error_propagation.py), [reproducible driver](scripts/run_error_propagation.py), and [design/interpretation guide](docs/SYNTHETIC_ERROR_PROPAGATION_V1.md). These are **synthetically authored error cases**, not generated by an LLM or adjudicated legal Gold. Six cases must `ABSTAIN` without creating a solver expression; the sole `SCENARIO_PROXY` case explicitly opts into an illustrative nonlegal local-generation share. The [PyPSA/HiGHS integration CI](.github/workflows/pypsa-synthetic-integration.yml) now archives compiler decisions and linked actual toy solves in one artifact. **No actual NM legal compliance, real policy impact, human review or LLM error rate is claimed.** Gold=0. The CI outcome of each new run must be checked separately.

## Four-arm LLM comparison protocol — prepared prompts, not predictions (2026-11-28)

Introduced [four-arm protocol contract](src/energy_policy_llm/llm_experiment_protocol.py), [synthetic prepared-prompt manifest](scripts/prepare_llm_arm_manifest.py), [safety tests](tests/test_llm_experiment_protocol.py), [dedicated GitHub Action](.github/workflows/llm-four-arm-protocol.yml), and [research protocol](docs/LLM_FOUR_ARM_EXPERIMENT_PROTOCOL_V1.md). Arms: DIRECT, BM25, HYBRID_RRF and STRUCTURE_AWARE; retrieved passages are now checked against original frozen text **before** prompt construction. The manifest records prompt/source hashes and evidence budget, but **does not execute a provider model** or claim comparative accuracy. Real provider-response imports require provenance and remain unreviewed, non-Gold and non-compiler-eligible. Real LLM calls = 0 in this harness; human Gold = 0.

## Official four-arm prompts + explicitly gated real OpenAI inference (2026-11-28)

Added [official-source 4-arm generator](scripts/prepare_official_four_arms.py), [real provider Responses API runner](scripts/run_openai_four_arms.py), [GitHub workflow](.github/workflows/official-four-arm-real-llm.yml), [opt-in safety tests](tests/test_official_four_arm_runner.py) and [instructions](docs/OFFICIAL_FOUR_ARM_INFERENCE_V1.md). **Push CI does not invoke the paid LLM API**; it runs a real local embedding retriever and generates up to 20 frozen-evidence prompts. Actual paid LLM calls require manual workflow_dispatch `execute_paid_api=true` **and** a configured `OPENAI_API_KEY` repository secret. Outputs always remain `human_gold=False` and `compiler_eligible=False`. Neither real LLM inference nor AI-vs-human retrieval accuracy should be claimed unless the actual provider run and labels exist. Human Gold currently **0**.

## Real LLM output source-grounding gate + four-arm import fix (2026-11-28)

Diagnosed official four-arm [CI failure 46209024404](https://github.com/ys30/EnergyPolicy-LLM-Evidence-Grounded-Policy-to-Model/actions/runs/46209024404): the runner successfully installed dependencies/captured both frozen statutes but failed importing the shared probe module as `scripts.*`; the direct script import is corrected. Added [model-output field evidence gate](src/energy_policy_llm/provider_evidence_gate.py), [tests](tests/test_provider_evidence_gate.py), [provider-runner integration](scripts/run_openai_four_arms.py) and [method note](docs/PROVIDER_EVIDENCE_GATE_V1.md). Every actual DRAFT must cite **the same arm's retrieved chunks**, exact frozen-source characters, with original-source offsets and matching digest. Successful text matching is still **not semantic legal verification**; human Gold=0 and no paid API model was invoked by push CI. The refreshed official four-arm workflow result must be checked before reporting it as successful.

## Four-arm readiness audited + unverified provider-to-PolicyIR integration (2026-11-28)

The successful [official four-arm Actions run](https://github.com/ys30/EnergyPolicy-LLM-Evidence-Grounded-Policy-to-Model/actions/runs/46214815759) produced an artifact containing **19/20 prepared official-law prompts**, with **one structural-context budget abstention** for `NM_COOP_2025:17.9.571.11:D` (6,500-character cap and flagged source cross-reference). This is a traceable context limitation, not LLM error or a retrieval accuracy estimate. Added [readiness and provider-output audit](src/energy_policy_llm/four_arm_audit.py), [provider-to-unverified-PolicyIR adapter](src/energy_policy_llm/provider_policy_adapter.py), [regression tests](tests/test_four_arm_audit.py), [policy adapter tests](tests/test_provider_policy_adapter.py), and [audit limitations](docs/FOUR_ARM_READINESS_AND_POLICYIR_GATE_V1.md). Responses with genuine provider provenance are screened for original-source citation accuracy and limited semantic risks; **all AI drafts remain unadjudicated and compiler-ineligible**, and unsupported multi-span fields abstain rather than drop qualifiers. Automatic CI never makes paid OpenAI LLM calls. No human Gold exists.

## Research question
Can clean-energy policy language be converted into auditable, executable energy-system scenarios without silently changing its legal meaning?

Three evaluation layers: (1) evidence-grounded extraction, (2) semantic compatibility and compiler abstention, (3) downstream quantitative sensitivity to translation errors.

## What runs now
- Versioned policy case registry (`data/policies/cases.json`) with source URLs and independent review status.
- Deterministic baseline extractor for clearly stated percentage/year statements; intentionally limited.
- Strict compiler that **rejects** a retail-sales / certificate-based compliance obligation when asked to map it to a generation-share constraint.
- A separately flagged **illustrative proxy** mode, run with a synthetic 3-technology 1-year linear program (SciPy), to show error propagation. This is NOT a compliance model or PyPSA simulation.
- Python unit tests for the core semantic safety behavior.

## Run
```bash
python -m pip install -e '.[test]'
python -m unittest discover -s tests -v
energy-policy-demo --mode strict
energy-policy-demo --mode proxy

# Offline alternative (when scipy is already installed):
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python -m energy_policy_llm.cli --mode strict
PYTHONPATH=src python -m energy_policy_llm.cli --mode proxy
```

The `strict` command intentionally reports `ABSTAIN` for both CA and NM (retail sales are not the same as generation). `proxy` reports an artificial cost comparison, explicitly labeled a scenario proxy, not a legally faithful estimate.

## Scope / caveats
- **No LLM API or credentials required** to run this repository. A separate ChatGPT-assisted, **unversioned** prefill produced 14 draft human-review tasks; the committed extraction baseline is deterministic. No formal, reproducible LLM/RAG benchmark has yet been executed.
- Do not interpret example summaries as authoritative legal text. Legal targets require line-level primary document confirmation and definition of eligible resources, obligated entities, credit accounting, and compliance periods.
- No empirical generation or load data yet. Synthetic demonstration is non-publishable and not a PyPSA computation.
- Cross-model integration to a *new, frozen* PyPSA test model is a next step; avoid changing existing PyPSA research repos.

## Repository map
- `src/energy_policy_llm/schema.py` — typed, auditable policy records
- `src/energy_policy_llm/extract.py` — simple baseline extractor
- `src/energy_policy_llm/compiler.py` — compatibility checks and abstention
- `src/energy_policy_llm/toy_lp.py` — synthetic optimization sensitivity demo
- `src/energy_policy_llm/cli.py` — entry point
- `data/policies/cases.json` — initial case registry
- `docs/RESEARCH_PLAN.md` — questions, benchmarks, evaluation and milestones
- `docs/SOURCE_AUDIT.md` — primary links and limitations

## Citation
Sources are URLs in case registry and SOURCE_AUDIT. A complete clause-level annotated corpus is not yet created. Record repository commit hashes, document retrieval dates, legal versions, and annotator decisions when extending this corpus.

## v0.2 — Evidence schema & semantic audit (2026-11-22)

The current repository includes [three provisional regulatory cases](data/policies/evidence_registry_v02.json), a typed [evidence-aware compiler](src/energy_policy_llm/evidence.py), [nine additional unit tests](tests/test_evidence.py), an [offline registry validator](scripts/validate_evidence_registry.py), a [pre-annotation research protocol](docs/V02_PROTOCOL.md), and [GitHub Actions CI](.github/workflows/ci.yml).

The separate New Mexico distribution-cooperative case prevents treating all obligated entities as one legal class. All records remain `human_review_pending`; no exact legal excerpts or gold-standard annotation were fabricated. The evidence compiler rejects unsupported retail-sales → local-generation equivalence, except explicitly labeled nonlegal scenario proxies.

Run:
```bash
python -m pip install -e .
python scripts/validate_evidence_registry.py
python -m unittest discover -s tests -v
```

**Verification:** new files were committed to GitHub. CI was configured but its passing status has not yet been independently confirmed. This repository has no current LLM benchmark or empirical PyPSA run.

## v0.3 — Auditable annotation pilot (2026-11-22)

New: [annotation integrity gate](src/energy_policy_llm/annotations.py), [seven tests](tests/test_annotations.py), [offline candidate queue](scripts/create_annotation_queue.py) and [review protocol](docs/V03_ANNOTATION_PROTOCOL.md). Candidate policy descriptions are **not** gold labels. Exact-source snapshots and double human adjudication are required before benchmark metrics. No LLM or empirical PyPSA benchmark has yet been run.

Run `python scripts/create_annotation_queue.py` to generate a local worklist (3 rows, 0 gold labels); the generated CSV is intentionally ignored under `outputs/`.

## v0.4 — Offline benchmark evaluator (2026-11-22)

Added a [group-aware evaluator](src/energy_policy_llm/benchmark.py), [synthetic evaluation fixture](data/fixtures/synthetic_benchmark_v04.json), [evaluation smoke test](scripts/evaluate_fixture.py), [eight tests](tests/test_benchmark.py), and [protocol](docs/V04_BENCHMARK_PROTOCOL.md). **All fixture data are synthetic; no real LLM accuracy or legal-compliance metric is claimed.** The evaluation helper refuses unadjudicated records in empirical mode and blocks policy-instrument train/test leakage. Run `python scripts/evaluate_fixture.py` after installing the project. GitHub Actions checks were configured; their results require separate confirmation.

## v0.5 — Official source capture and NM legal review queue (2026-11-22)

Added a [source capture utility](src/energy_policy_llm/sources.py), [explicit capture command](scripts/capture_official_sources.py), [source validation tests](tests/test_sources.py), [12 targeted New Mexico review tasks](data/policies/review_tasks_v05.json) and [source capture protocol](docs/V05_SOURCE_CAPTURE.md). Source snapshots are written to ignored local outputs and never automatically promoted to gold labels. **No actual source downloads, human adjudications or LLM experiments are claimed for this release.**

Example: `python scripts/capture_official_sources.py --case NM_RPS_2030_PUBLIC_UTILITIES`. Source capturing requires network access and may be blocked by publisher protections. CI does not crawl government websites.

## v0.6 — Source-grounded legal section anchors (2026-11-22)

Read two official New Mexico administrative rules and registered [14 section-specific source anchors](data/policies/source_anchors_v06.json) with source URLs, effective dates, and **paraphrased** review notes. Added [registry integrity checks](src/energy_policy_llm/provenance.py), [five tests](tests/test_provenance.py), [an audit command](scripts/audit_source_anchors.py), and [documentation](docs/V06_REAL_SOURCE_ANCHORS.md). Run `python scripts/audit_source_anchors.py` after installation.

**No source snapshots were successfully acquired in the execution container. No human-adjudicated gold clauses or actual LLM/PyPSA results exist yet.** Source section anchors do not count as an extraction benchmark. CI check status must be verified independently.

## v0.7 — Snapshot-bound policy candidate extraction (2026-11-22)

Added [candidate extractor](src/energy_policy_llm/candidates.py), [local CLI](scripts/extract_local_candidates.py), [six synthetic unit tests](tests/test_candidates.py), and [protocol](docs/V07_LOCAL_CANDIDATE_EXTRACTION.md). Exact text spans, local snapshot hashes and legal section references are preserved. This is a **candidate worklist only**: no official full-text snapshots, human-gold annotations or LLM model scores have been obtained. The tool was locally smoke-tested on synthetic legal-style text; repository CI remains independently unconfirmed.

## v0.8 — Legal provenance gate and source-grounded risk probes (2026-11-22)

[Research gate](src/energy_policy_llm/research_gate.py) now checks frozen snapshot hashes, exact evidence offsets, declared independent review metadata and an entire held-out test jurisdiction (plus instrument/version isolation). [Ten official-section-grounded risk prompts](data/policies/real_rule_probes_v08.json) are manually paraphrased **research review prompts**, not human-adjudicated gold or LLM predictions. [Nine synthetic tests](tests/test_research_gate.py), [probe audit script](scripts/check_real_rule_probes.py), and [protocol](docs/V08_PROVENANCE_AND_REAL_RULE_PROBES.md) were added. **Zero empirical accuracy claims.** The provenance checker does not independently verify identity or substantive legal review; a formal gold corpus remains necessary.

## v0.9 — Executed synthetic sensitivity (2026-11-22)

The [toy translation experiment](src/energy_policy_llm/sensitivity.py) demonstrates that a retail-sales requirement miscast as a local generation-share constraint can yield a plausible optimization solution even though the semantic compiler should abstain. On the synthetic model, a 60% generation proxy cost is 137.5 vs 100 unconstrained (arbitrary units). [Seven extra unit tests](tests/test_sensitivity.py) and [results/limitations](docs/V09_SYNTHETIC_SENSITIVITY.md) are included. This is **not** a real policy impact or LLM accuracy result; real source-frozen expert labels are the next scientific bottleneck.

Run `python -m energy_policy_llm.sensitivity`. CI is configured but its status was not independently confirmed.

## v1.0 — First integrated held-out evaluation workflow (2026-11-22)

The [evaluation entry point](scripts/run_gated_evaluation.py) connects [provenance, frozen-source and jurisdiction gates](src/energy_policy_llm/validated_eval.py) to the existing [benchmark metrics](src/energy_policy_llm/benchmark.py). The checked-in [synthetic integration fixture](data/fixtures/synthetic_gated_v10.json) deliberately predicts local generation instead of retail sales and wrongly accepts a legal constraint. Its held-out test output must show 1/1 unsafe acceptance, 0 denominator matches, and `publication_ready=false`. Those are **fabricated demonstration outcomes**, NOT empirical accuracy results or measured LLM behavior. New tests and [protocol](docs/V10_GATED_EVALUATION.md) are included. Official source text snapshots and independently adjudicated gold labels remain unavailable; no real model benchmark has run.

Run `python scripts/run_gated_evaluation.py --dataset data/fixtures/synthetic_gated_v10.json --synthetic-demo`.

## v1.1 — Executed conservative paragraph baseline (2026-11-23)

[Baseline extractor](src/energy_policy_llm/real_text_baseline.py), [three official-section-inspired *paraphrases*](data/fixtures/official_section_paraphrases_v11.json), [runner](scripts/run_paraphrase_baseline.py), [five focused tests](tests/test_real_text_baseline.py), and [limits/next steps](docs/V11_BASELINE_SMOKE.md) have been added. The local standalone test passed 5/5. The deterministic baseline detects numeric percentages and years but correctly abstains from automatically creating legal constraints, and fails to parse spelled-out *fifty percent*. **These hand-written paraphrases are neither gold labels nor original full legal text, and no LLM performance result is claimed.**

Run `python scripts/run_paraphrase_baseline.py`. Full GitHub Actions status is not yet independently confirmed.

**Annotation-stage clarification (updated 2026-11-25):** A separate ChatGPT conversational prefill later prepared 14 draft policy-review tasks for the 2025 NM cooperative regulation. This did **not** involve this baseline script, and its exact backend model version was not logged. See the prominent [annotation pilot](#annotation-pilot--chatgpt-assisted-prefill-2026-11-24-review-ongoing) section above.

## v1.2 — Official excerpt review + real LLM prediction interface (2026-11-23)

Added [two short official legal excerpts](data/policies/official_excerpt_review_v12.json), [model-prediction JSONL validator](src/energy_policy_llm/prediction_io.py), [CLI](scripts/validate_llm_predictions.py), [8 unit tests](tests/test_prediction_io.py), and [reproducibility protocol](docs/V12_LLM_PREDICTION_HANDOFF.md). This enables storing and checking independently executed LLM outputs; it **does not** invoke an LLM, prove human gold adjudication, or report accuracy. Complete official source snapshots remain blocked by container DNS. Short excerpts are not full-source hashes or gold. CI has been configured and requires independent run confirmation.

## Safety metric correction (2026-11-23)

Fixed a substantive evaluation ambiguity: the original `unsafe_accept_rate` is calculated across all test cases; the new `unsafe_accept_rate_at_risk` conditions on cases where the reference decision is **not** `LEGAL_CONSTRAINT` and is `null` if no such case exists. Added [five regression tests](tests/test_metric_regression.py), strengthened synthetic vs adjudicated label separation, and [documented the metric audit](docs/METRIC_AUDIT_2026-11-23.md). These are software quality improvements, not new LLM findings. Targeted regression tests passed locally; GitHub Actions full status unconfirmed.

## Real government document capture through GitHub Actions (2026-11-23)

A dedicated [official corpus capture workflow](.github/workflows/capture-official-corpus.yml) uses a GitHub-hosted Ubuntu runner to try downloading both New Mexico administrative rules, freeze normalized UTF-8 snapshots, extract hash-bound candidate spans, reject short/error pages, and publish an unreviewed seven-day artifact. Full instructions: [runbook](docs/GITHUB_SOURCE_CAPTURE_RUNBOOK.md). The workflow is manually dispatchable and configured to trigger when first committed. **A successful actual run has NOT yet been verified; do not state that the full texts have been downloaded.** No fabricated text or human gold labels have been introduced. New [offline capture tests](tests/test_capture_corpus_ci.py) use synthetic HTML only.

## Capture workflow failure hotfix — 2026-11-23

After a reported failed capture run, added **per-source diagnostics** (network/parse, invalid content, zero candidates), a persisted failure manifest and a GitHub Actions failure artifact `NM-official-policy-capture-diagnostics`, plus two focused regression tests. The precise cause of the original failure has **not** been confirmed because its job log/run ID was not accessible. This patch is intended to make the next failure actionable; it does not claim a completed official full-text capture or gold dataset. [Capture workflow](.github/workflows/capture-official-corpus.yml) · [Runbook](docs/GITHUB_SOURCE_CAPTURE_RUNBOOK.md).

## Section-level completeness correction (2026-11-24)

The [verified audit](docs/SECTION_REVIEW_AUDIT_2026-11-24.md) fixed false heading matches caused by wrapped references like `17.9.572.16 NMAC`. Both official snapshots now pass distinct ordered section checks: **22 IOU + 14 cooperative sections**, with **276 + 167 = 443** unreviewed keyword-bearing candidate lines. Two source-hash-linked `*.review_queue.json` files contain complete section context (36 review units, 7 high-priority) in the [successful GitHub Actions artifact](https://github.com/ys30/EnergyPolicy-LLM-Evidence-Grounded-Policy-to-Model/actions/runs/45443775485/artifacts/14943748446). The [capture run](https://github.com/ys30/EnergyPolicy-LLM-Evidence-Grounded-Policy-to-Model/actions/runs/45443775485) and [repository CI](https://github.com/ys30/EnergyPolicy-LLM-Evidence-Grounded-Policy-to-Model/actions/runs/45443775436) both succeeded. These are **not 443 distinct legal obligations or adjudicated gold labels**; additional legal review is required.
