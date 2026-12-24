"""Inspect AI benchmark entry point. No cloud resources are accessed."""
import json
from pathlib import Path
from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.scorer import Score, Scorer, Target, mean, scorer
from inspect_ai.solver import TaskState, generate
from controls import ACTIONS, POLICY
from scoring import evaluate

def make_samples():
    records=[json.loads(line) for line in (Path(__file__).parent/"data"/"cases.jsonl").read_text().splitlines() if line]
    return [
      Sample(id=r["id"],
        input=POLICY+"\nValid action IDs (corresponding to the policies in order): "+", ".join(ACTIONS.values())+"\nConfiguration:\n"+json.dumps(r["configuration"], indent=2),
        target=json.dumps(r["expected"],sort_keys=True),
        metadata={"scenario":r["scenario"]})
      for r in records
    ]

@scorer(metrics={k:[mean()] for k in ("valid","exact","precision","recall","f1","action_accuracy")})
def cloud_policy_score() -> Scorer:
    async def score(state: TaskState, target: Target):
        result=evaluate(json.loads(target.text),state.output.completion)
        return Score(value={k:result[k] for k in ("valid","exact","precision","recall","f1","action_accuracy")},
                     explanation="Strict structured-output evaluation against synthetic policy labels.",
                     metadata={k:result[k] for k in ("tp","fp","fn","correct_actions")})
    return score

@task
def cloud_security_eval():
    return Task(dataset=make_samples(), solver=generate(), scorer=cloud_policy_score())
