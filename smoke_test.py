"""End-to-end Inspect integration smoke test; NOT an LLM evaluation."""
import json
from tempfile import TemporaryDirectory
from inspect_ai import eval
from inspect_ai.model import ModelOutput, get_model
from benchmark import cloud_security_eval
from controls import reference_findings
from scoring import serialize

def reference_mock(messages, tools, tool_choice, config):
    # The mock model uses a deterministic policy checker, not generation.
    content = messages[-1].text
    configuration = json.loads(content.split("Configuration:\n", 1)[1])
    answer = serialize(reference_findings(configuration))
    return ModelOutput.from_content(model="mockllm/reference", content=answer)

def main():
    with TemporaryDirectory(prefix="cloud-eval-smoke-") as path:
        model=get_model("mockllm/reference", custom_outputs=reference_mock)
        results=eval(cloud_security_eval(),model=model,limit=3,log_dir=path,display="plain")
        assert len(results)==1 and results[0].status=="success"
        scores=[s.scores["cloud_policy_score"].value for s in results[0].samples]
        assert len(scores)==3 and all(s["exact"]==1 and s["valid"]==1 for s in scores)
        print("PASS: Inspect completed 3/3 deterministic mock cases with correct parsing and scoring. No real model was used.")
if __name__=="__main__": main()
