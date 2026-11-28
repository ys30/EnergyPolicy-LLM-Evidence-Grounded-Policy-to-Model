"""Generate four-arm execution plan for a synthetic question; NO provider calls."""
import json
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path
from energy_policy_llm.llm_experiment_protocol import (
    ARMS, PolicyQuery, EvidenceSelection, prepare_prompt)

def main():
    text=("A distribution cooperative shall obtain eligible renewable "
          "energy certificates for fifty percent of retail sales.")
    sha=sha256(text.encode("utf-8")).hexdigest()
    task=PolicyQuery("SYN-PROMPT-001","SYNTHETIC_STATUTE",sha,
                     "Extract the obligated entity, percentage, accounting denominator and caveats.")
    evidence=(EvidenceSelection("SYN:8:C","SYNTHETIC_STATUTE",sha,
                                0,len(text),text),)
    prompts=[prepare_prompt(task,arm,() if arm=="DIRECT" else evidence,source_text=text)
             for arm in ARMS]
    report={
        "manifest_type":"SYNTHETIC_FOUR_ARM_PROMPTS_ONLY",
        "real_llm_calls":0,"human_gold_count":0,
        "model_id":None,"experiment_results":None,
        "prompts":[asdict(p) for p in prompts],
    }
    assert all(p.status=="PREPARED_NOT_EXECUTED" for p in prompts)
    path=Path("outputs/llm_experiment/four_arm_prepared_only.json")
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({"prepared_arms":[p.arm for p in prompts],
                      "real_llm_calls":0,"human_gold_count":0,
                      "output":str(path)},indent=2))

if __name__=="__main__":
    main()
