"""Summarise a completed Inspect run by scenario; pass the path to a .eval log."""
import argparse
from collections import defaultdict
from inspect_ai.log import read_eval_log
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log")
    args=parser.parse_args()
    log=read_eval_log(args.log)
    if log.status!="success": raise SystemExit(f"Run is {log.status}; do not report incomplete results as complete.")
    groups=defaultdict(list)
    for sample in log.samples or []:
        score=sample.scores["cloud_policy_score"]
        row=score.value
        groups[sample.metadata["scenario"]].append(row)
        groups["all"].append(row)
    if not groups: raise SystemExit("No scored samples.")
    print(f"Model: {log.eval.model}; scored cases: {len(groups['all'])}")
    print("| Scenario | n | Valid | Exact | Precision | Recall | F1 | Action accuracy |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    for label, rows in sorted(groups.items()):
        values=[sum(float(r[k]) for r in rows)/len(rows) for k in ("valid","exact","precision","recall","f1","action_accuracy")]
        print(f"| {label} | {len(rows)} | "+" | ".join(f"{v:.1%}" for v in values)+" |")
if __name__=="__main__": main()
