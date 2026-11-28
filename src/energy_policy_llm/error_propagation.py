"""Deterministic adversarial policy-to-model error propagation audit.

All cases are synthetic, authored counterexamples, NOT LLM outputs or human Gold.
Only the previously tested 50%-generation proxy is passed to PyPSA HiGHS;
the other cases test compilation guardrails without inventing solver outcomes.
"""
from dataclasses import asdict, dataclass, replace
from typing import Any
from .compiler_v2 import compile_policy
from .model_profile import synthetic_profile
from .policy_ir import LegalType, MetricV2, PolicyIR

SOURCE = "a"*64  # deliberately synthetic; not the official NM source SHA
CONDITIONS = ("technical","reliability","affordability")

@dataclass(frozen=True)
class SyntheticErrorCase:
    case_id: str
    family: str
    label: str
    rule: PolicyIR
    allow_proxy: bool
    expected_status: str
    downstream_solver_link: str | None = None
    explanation: str = ""

def _base():
    return PolicyIR("SYN-2030", SOURCE, "SYN.8(C)", LegalType.TARGET,
                    MetricV2.RENEWABLE_RETAIL_SALES, "distribution_cooperative",
                    year=2030, target_fraction=0.50, evidence_verified=False,
                    human_adjudicated=False)

def synthetic_error_cases() -> tuple[SyntheticErrorCase,...]:
    baseline=_base()
    return (
        SyntheticErrorCase("E00","correct_scope","unverified retail-sales RPS",baseline,False,
                           "ABSTAIN",explanation="Frozen-source evidence has not been adjudicated"),
        SyntheticErrorCase("E01","denominator_conflation","explicitly requested local generation proxy",
                           replace(baseline,evidence_verified=True),True,"SCENARIO_PROXY",
                           downstream_solver_link="nonlegal_generation_proxy",
                           explanation="Toy proxy is opt-in and not legally equivalent"),
        SyntheticErrorCase("E02","fraction_error","percentage differs from source",
                           replace(baseline,target_fraction=.8,evidence_verified=False),
                           False,"ABSTAIN",
                           explanation="Mismatch should be stopped upstream by field evidence checker"),
        SyntheticErrorCase("E03","missing_REC","retail-sales semantics with no REC ledger",
                           replace(baseline,evidence_verified=True),False,"ABSTAIN",
                           explanation="Missing retail-sales and REC capabilities in sparse model"),
        SyntheticErrorCase("E04","condition_omission","2050 rule with required conditions",
                           replace(baseline,year=2050,target_fraction=.8,
                                   legal_type=LegalType.CONDITIONAL_TARGET,
                                   condition_ids=CONDITIONS,condition_operator="ALL",
                                   evidence_verified=True),False,"ABSTAIN",
                           explanation="A 2050 conditional requirement cannot be automatically activated"),
        SyntheticErrorCase("E05","source_ambiguity","ambiguous original legal cross references",
                           replace(baseline,evidence_verified=True,source_ambiguity=True),
                           True,"ABSTAIN",explanation="Even explicit proxy opt-in cannot override ambiguity"),
        SyntheticErrorCase("E06","entity_mismatch","wrong obligated organization",
                           replace(baseline,evidence_verified=True,entity_id="unmapped_utility"),
                           True,"ABSTAIN",explanation="Missing model-to-legal-entity mapping"),
    )

def compile_synthetic_matrix() -> dict[str,Any]:
    profile=synthetic_profile()
    results=[]
    for case in synthetic_error_cases():
        plan=compile_policy(case.rule,profile,allow_proxy=case.allow_proxy)
        if plan.status != case.expected_status:
            raise AssertionError(f"{case.case_id}: expected {case.expected_status}, got {plan.status}")
        if plan.status=="SCENARIO_PROXY" and plan.legal_equivalence:
            raise AssertionError("Nonlegal proxy must never be legally equivalent")
        if plan.status=="ABSTAIN" and plan.expression is not None:
            raise AssertionError("Abstained case must not emit an executable expression")
        results.append({
            "case_id":case.case_id,"error_family":case.family,"label":case.label,
            "annotator_origin":"SYNTHETIC_AUTHORED_TEST_FIXTURE_NOT_MODEL_PREDICTION",
            "policy_ir":asdict(case.rule),
            "allow_proxy":case.allow_proxy,"expected_status":case.expected_status,
            "compiler_plan":asdict(plan),
            "downstream_solver_link":case.downstream_solver_link,
            "interpretation":case.explanation,
        })
    return {
        "experiment_type":"SYNTHETIC_POLICY_TRANSLATION_ERROR_PROPAGATION",
        "gold_count":0,"llm_calls":0,"model_generated_errors":False,
        "source_is_official_NM":False,"case_count":len(results),
        "compiler_cases":results,
    }

def run_with_optional_pypsa() -> dict[str,Any]:
    report=compile_synthetic_matrix()
    from .pypsa_synthetic_experiment import run_comparison
    solved=run_comparison()
    if solved["baseline"]["legal_compliance_established"] or solved["generation_proxy"]["legal_compliance_established"]:
        raise AssertionError("This synthetic optimization cannot establish legal compliance")
    rows=[r for r in report["compiler_cases"] if r["downstream_solver_link"]]
    if len(rows)!=1 or rows[0]["compiler_plan"]["status"]!="SCENARIO_PROXY":
        raise AssertionError("Only the known nonlegal proxy can trigger a solver scenario")
    report["pypsa_solver_called"]=True
    report["pypsa_synthetic_linked_comparison"]=solved
    report["safety_boundary"]="No ABSTAIN plan is dispatched to PyPSA; only opted-in synthetic proxy is solved"
    return report
