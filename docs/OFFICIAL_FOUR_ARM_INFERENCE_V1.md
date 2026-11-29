# Official four-arm LLM inference v1 — explicit API gate

**2026-11-28.** A real provider runner has now been implemented, but **automatically triggered push jobs are dry runs**: they capture/verify two frozen official NM regulations, load a genuine revision-locked sentence-transformer and prepare Direct LLM, BM25-RAG, Hybrid RRF and Structure-Aware prompts. No paid language-model call or artificial answer is made by push CI.

## What is now implemented

- [Official four-arm prompt preparation](../scripts/prepare_official_four_arms.py): five preselected source-linked cooperative policy questions, each with four arms = **up to 20 prepared prompts**. Embeddings are actually computed. Every RAG excerpt is verified byte-to-text from a frozen-source SHA and original character offsets. Any over-budget entire clause is **rejected, never truncated**.
- [OpenAI Responses API model runner](../scripts/run_openai_four_arms.py): imports the provider SDK only after verifying both an explicit `--execute-paid-api` switch and an available `OPENAI_API_KEY`; requires `--model` and records actual provider `response.id`, returned `response.model`, model usage, prompt SHA, raw JSON, parse outcomes, and `human_gold=False`, `compiler_eligible=False`. API requests use `store=False`.
- [CI](../.github/workflows/official-four-arm-real-llm.yml): automatic pushes perform **retrieval-only, no-API-cost** runs. A workflow-dispatch with `execute_paid_api=true` and the repository's own `OPENAI_API_KEY` secret explicitly enables the provider calls. Cap = 20 prepared requests; no retries are implemented, so there is no hidden repeated billing.
- [Safety tests](../tests/test_official_four_arm_runner.py): reject absent opt-in, absent key, and unrecognized manifest before provider import.

## How to launch real inference

1. Add a repository secret named `OPENAI_API_KEY` from a separately managed OpenAI Platform project/API billing account (never commit or upload an API key).
2. Open **GitHub Actions → official-four-arm-real-llm → Run workflow**.
3. Set `execute_paid_api=true`, select the exact available `model_id` and dispatch. This can incur API usage charges; the default is `false` and has no provider calls.
4. Download the artifact `official-four-arm-prompts-and-optional-unreviewed-predictions`. Actual model responses appear only if live inference was explicitly enabled and completed.

The model ID in the workflow is merely a default selection and should be checked against accessible models. An OpenAI Platform API key is **not** the same as a ChatGPT subscription. Official documents are sent to the external model only during an explicitly enabled inference run.

## Research limitations

These five questions are **target-informed diagnostic prompts**, not held-out questions drawn independently from human Gold; formal accuracy and RAG improvement cannot yet be calculated. The resulting language-model draft JSON is **not proof of valid legal fields or source entailment**. The provider-specific runner validates basic JSON and provenance; full field-by-field span matching and semantic review remain separate. The DIRECT arm has no retrieved original law; it may correctly abstain.

**Gold=0; no trained field-level entailment model, no real LLM predictions at the time of the initial implementation, and no real legal compliance or authorized policy-to-PyPSA mapping are asserted.**
