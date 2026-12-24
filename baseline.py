"""Produce honest offline reference results (not LLM performance)."""
import csv, json
from pathlib import Path
from collections import Counter
from controls import reference_findings
from scoring import evaluate, serialize
BASE=Path(__file__).parent
def main():
    records=[json.loads(l) for l in (BASE/"data/cases.jsonl").read_text().splitlines() if l]
    rows=[]
    for r in records:
        for name, findings in [("no-findings",{}),("deterministic-reference",reference_findings(r["configuration"]))]:
            rows.append({"baseline":name,"case":r["id"],"scenario":r["scenario"],**evaluate(r["expected"],serialize(findings))})
    path=BASE/"reports"; path.mkdir(exist_ok=True)
    with (path/"baseline_results.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    counts=Counter(r["scenario"] for r in records)
    coverage=Counter(k for r in records for k in r["expected"])
    output=["# Offline benchmark results","", "These are actual results from executing two deterministic baselines on the committed synthetic dataset; **no language model was evaluated**. The reference detector implements the scoring specification, so its perfect score verifies dataset consistency, not real-world effectiveness.","",f"Cases: {len(records)} ({dict(counts)}).", "", "| Baseline | Exact case match | Macro F1 | Micro precision | Micro recall | Action recall |", "|---|---:|---:|---:|---:|---:|"]
    for name in ("no-findings","deterministic-reference"):
        group=[r for r in rows if r["baseline"]==name]
        tp,fp,fn=(sum(r[k] for r in group) for k in ("tp","fp","fn"))
        values=[sum(r["exact"] for r in group)/len(group),sum(r["f1"] for r in group)/len(group),tp/(tp+fp) if tp+fp else 0,tp/(tp+fn) if tp+fn else 0,sum(r["correct_actions"] for r in group)/(tp+fn) if tp+fn else 0]
        output.append("| "+name+" | "+" | ".join(f"{v:.1%}" for v in values)+" |")
    output+=["","## Finding coverage","", "| Policy violation | Count |", "|---|---:|"]+[f"| {k} | {v} |" for k,v in sorted(coverage.items())]
    output += ["","## Interpretation","","The empty baseline measures the burden of missed findings. The reference baseline is a consistency check and an attainable ceiling for this simplified policy. A useful LLM study should report scores on clean, single and compound cases separately and compare remediation correctness alongside finding recall. No claim about frontier-model performance can be made until a real model run is completed."]
    (path/"baseline_report.md").write_text("\n".join(output)+"\n")
    print("\n".join(output))
if __name__=="__main__":main()
