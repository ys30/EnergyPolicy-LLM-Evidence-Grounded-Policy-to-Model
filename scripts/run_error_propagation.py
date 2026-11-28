"""Synthetic policy error matrix; optionally link to real HiGHS toy solves."""
import argparse
import json
from pathlib import Path
from energy_policy_llm.error_propagation import (
    compile_synthetic_matrix,run_with_optional_pypsa)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--with-pypsa",action="store_true",
                   help="Execute two actual PyPSA HiGHS optimizations on synthetic inputs")
    p.add_argument("--output",type=Path,
                   default=Path("outputs/error_propagation/synthetic_error_matrix.json"))
    a=p.parse_args()
    result=run_with_optional_pypsa() if a.with_pypsa else compile_synthetic_matrix()
    if not a.with_pypsa:
        result["pypsa_solver_called"]=False
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({
        "case_count":result["case_count"],
        "abstentions":sum(r["compiler_plan"]["status"]=="ABSTAIN" for r in result["compiler_cases"]),
        "opt_in_proxy_count":sum(r["compiler_plan"]["status"]=="SCENARIO_PROXY" for r in result["compiler_cases"]),
        "pypsa_solver_called":result["pypsa_solver_called"],
        "gold_count":result["gold_count"],
        "output":str(a.output)},indent=2))

if __name__=="__main__":
    main()
