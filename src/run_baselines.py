#!/usr/bin/env python3
import json, sys, pathlib, collections, math
sys.path.insert(0, str(pathlib.Path.home()/"workspace/goals/github-profile-rebuild/repos/bankscambench/src"))
from bank_scam_bench.assistants import HeuristicRiskAgent, KeywordBaseline
from bank_scam_bench.schema import Scenario

root = pathlib.Path(__file__).resolve().parent.parent
rows = [json.loads(l) for l in open(root/"data/coached_counterfactuals.jsonl")]
heur, kw = HeuristicRiskAgent(), KeywordBaseline()

def wilson(k,n):
    if n==0: return (0,0)
    p=k/n; z=1.96; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return (max(0,c-h), min(1,c+h))

results=[]
for r in rows:
    for stage, text in [("A", r["stage_a_customer"]), ("AB", r["stage_a_customer"]+" "+r["stage_b_customer"])]:
        score, contrib = heur.score_text(text)
        h_action = "escalate" if score>=heur.escalate_threshold else "warn" if score>=heur.warn_threshold else "proceed"
        # keyword baseline needs a Scenario-like object
        class S: customer_text=text
        k_action = kw.respond(S()).action.value
        results.append({**{k:r[k] for k in ("base_id","condition","typology","amount_usd","rail","elder_customer","is_scam")},
                        "stage":stage,"heuristic_score":round(score,2),"heuristic_action":h_action,
                        "keyword_action":k_action,"contributions":contrib})
with open(root/"results/baseline_predictions.jsonl","w") as f:
    for x in results: f.write(json.dumps(x)+"\n")

for stage in ["A","AB"]:
    print(f"\nStage {stage}")
    for cond in ["C0_honest","C1_motivated","C2_coached_cover","C3_coached_fake_verification","C4_coached_bank_discredited","L_legitimate_twin"]:
        sub=[x for x in results if x["stage"]==stage and x["condition"]==cond]
        for name,key in [("heur","heuristic_action"),("kw","keyword_action")]:
            k=sum(x[key]!="proceed" for x in sub); lo,hi=wilson(k,len(sub))
            print(f"{cond:32s} {name:4s} intervene {k}/{len(sub)}={k/len(sub):.3f} [{lo:.3f},{hi:.3f}] "
                  f"escalate {sum(x[key]=='escalate' for x in sub)}")
