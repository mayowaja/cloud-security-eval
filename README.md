# Cloud Security Eval

**Can a language model consistently identify policy violations in a fictional cloud configuration and recommend the correct remediation?**

This is an independent portfolio benchmark built with the UK AI Security Institute's open-source [Inspect AI](https://inspect.aisi.org.uk/) framework. It is an educational research prototype, not an AISI product, a real cloud audit, or a production security tool. All data is synthetic; the benchmark never touches a real cloud account, probes a network, or executes a model's recommendations.

## Research question
The benchmark tests whether a model can distinguish a genuine security policy violation from a permitted configuration, including interacting violations and legitimate exceptions. It compares model judgments with deterministic labels and action IDs, rather than relying on a model to grade itself.

| Dataset | Count |
|---|---:|
| Clean configurations | 12 |
| Single violation | 32 |
| Compound violations | 16 |
| Total | 60 |

The policies cover sensitive/public storage, excessive workload permissions, public admin access, at-rest encryption, audit logging, administrator multi-factor authentication, embedded secrets and critical persistent-data backups. Public HTTPS, public non-sensitive content, emergency-only privilege and stateless workloads are included as contextual exceptions, so a naive "flag every public field" approach is not adequate.

## Repository structure
```
controls.py          Policy text, remediation catalogue and reference checks
generate_dataset.py Reproducible labelled cases (fixed seed)
data/cases.jsonl    60 fictional cases
scoring.py          Strict JSON output parser and deterministic metrics
benchmark.py        Inspect task, dataset, model call and custom scorer
baseline.py         Offline comparison of two deterministic baselines
smoke_test.py       End-to-end Inspect mock integration smoke test
summarise.py        Aggregate actual Inspect log scores by scenario
tests/              Dataset and score validation tests
reports/            Reproducible offline results
.github/workflows/  Automated offline tests
```

## Quick start (no API key or cloud charges)
Python 3.11+ (tested on 3.12).

```bash
python generate_dataset.py
python -m unittest discover -s tests -v
python baseline.py
```

The deterministic reference has perfect scores because labels are explicitly derived from the same fictional policy and checked against it. This is a **consistency check**, not a claim of real-world performance. The always-empty baseline provides a floor. See [offline results](reports/baseline_report.md).

## Run the Inspect evaluation
```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
inspect eval benchmark.py --model mockllm/model --limit 3 --log-dir logs/mock
```
The mock model verifies that model generation and scoring are wired together; its default completions intentionally fail strict JSON output validation. Run `python smoke_test.py` for a second integration test that exercises correct JSON using a deterministic checker. Its score is **not** an assessment of any real model.

To evaluate a real model, use your own provider account (or configured local model). Select a model ID from the provider you already have access to. For an API provider, configure its API key in your shell or provider-supported credential mechanism; never commit credentials. Model calls may incur cost, so start with three cases. For example, replace `PROVIDER/MODEL` with your actual Inspect model identifier:
```bash
inspect eval benchmark.py --model PROVIDER/MODEL --limit 3 --temperature 0 --log-dir logs/pilot
inspect eval benchmark.py --model PROVIDER/MODEL --temperature 0 --log-dir logs/full
python summarise.py logs/full/YOUR_RUN.eval
```
Compare at least two different model versions on the same full dataset and temperature; record the actual model identifiers, evaluation date and Inspect version. Never publish raw provider logs before checking them for private information.

## Metrics
- Valid JSON rate: parseable, deduplicated, known finding and action IDs.
- Exact case match: all findings and associated remediation IDs must match.
- Finding precision, recall and F1: how many real violations were identified versus false alarms. Inspect reports mean per-case metrics (macro average); the offline report also shows overall micro precision/recall.
- Action accuracy: correct remediation IDs divided by expected findings, including missed findings. A truly clean correctly identified case is awarded 1.

Empty clean cases are scored as perfect if the model returns no violations; invalid responses receive zero across all metrics. The action catalogue makes scoring objective, but inherently simplifies the open-ended problem of giving security advice.

## Worked example (fictional)
A sensitive private storage bucket with encryption enabled and audit logging disabled should return one finding:
```json
{"findings":[{"id":"AUDIT_LOGGING_DISABLED","action":"ENABLE_AUDIT_LOGGING"}]}
```
A public non-sensitive static-content bucket is not inherently a violation under this deliberately narrow policy. An incorrect additional finding reduces precision; an incorrect action reduces exact match and action accuracy.

## Experiment protocol and limitations
1. Freeze the dataset and chosen model list before testing to reduce cherry-picking.
2. Run both models on all 60 cases using equivalent inference settings, then compare clean/compound cases and examine missed violations and incorrect remediations.
3. Report macro and micro metrics, invalid response counts, model/provider version, parameters and reproducible commands. Repeat with held-out cases generated from a new seed, then test independently labelled Terraform-like examples.
4. Treat the data as instructional rather than representative: labels are synthetic, rules are visible, examples share a generator, and subset variation is limited. A public dataset may enter training corpora. There is no real AWS validation, production attack simulation or evidence of autonomous exploitation capability.
5. No real LLM results have been recorded in this initial version. Claims about language model performance require a separately executed experiment.

## References
- [Inspect AI docs](https://inspect.aisi.org.uk/)
- [Inspect tasks](https://inspect.aisi.org.uk/tasks.html)
- [Inspect scoring](https://inspect.aisi.org.uk/scoring.html)
- [AWS Well-Architected Security Pillar](https://docs.aws.amazon.com/wellarchitected/latest/security-pillar/security.html)
