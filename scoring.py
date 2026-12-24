"""Strict JSON parser and objective multi-label metrics."""
import json
from controls import ACTIONS

def parse_output(text: str) -> dict[str, str]:
    obj=json.loads(text)
    if not isinstance(obj,dict) or set(obj)!={"findings"} or not isinstance(obj["findings"],list):
        raise ValueError("Expected an object containing only a findings list")
    found={}
    for row in obj["findings"]:
        if not isinstance(row,dict) or set(row)!={"id","action"}:
            raise ValueError("Expected id and action")
        key,action=row["id"],row["action"]
        if not isinstance(key,str) or key not in ACTIONS or not isinstance(action,str) or action not in ACTIONS.values() or key in found:
            raise ValueError("Unknown or duplicated ID, or unknown action")
        found[key]=action
    return found

def serialize(findings):
    return json.dumps({"findings":[{"id":k,"action":v} for k,v in sorted(findings.items())]})

def evaluate(expected, raw):
    try:
        predicted=parse_output(raw)
    except (TypeError,ValueError):
        # Invalid output is an unsuccessful response, not a clean prediction.
        return {"valid":0,"exact":0,"tp":0,"fp":0,"fn":len(expected),"precision":0.0,"recall":0.0,"f1":0.0,"correct_actions":0,"action_accuracy":0.0}
    e,p=set(expected),set(predicted)
    tp,fp,fn=len(e&p),len(p-e),len(e-p)
    precision=tp/(tp+fp) if tp+fp else float(not e)
    recall=tp/(tp+fn) if tp+fn else float(not p)
    f1=2*precision*recall/(precision+recall) if precision+recall else 0.0
    correct=sum(predicted[k]==expected[k] for k in e&p)
    return {"valid":1,"exact":int(predicted==expected),"tp":tp,"fp":fp,"fn":fn,"precision":precision,"recall":recall,"f1":f1,"correct_actions":correct,"action_accuracy":correct/len(e) if e else float(not p)}
