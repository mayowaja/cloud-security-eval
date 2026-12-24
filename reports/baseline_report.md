# Offline benchmark results

These are actual results from executing two deterministic baselines on the committed synthetic dataset; **no language model was evaluated**. The reference detector implements the scoring specification, so its perfect score verifies dataset consistency, not real-world effectiveness.

Cases: 60 ({'compound': 16, 'single': 32, 'clean': 12}).

| Baseline | Exact case match | Macro F1 | Micro precision | Micro recall | Action recall |
|---|---:|---:|---:|---:|---:|
| no-findings | 20.0% | 20.0% | 0.0% | 0.0% | 0.0% |
| deterministic-reference | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |

## Finding coverage

| Policy violation | Count |
|---|---:|
| ADMIN_MFA_DISABLED | 8 |
| AUDIT_LOGGING_DISABLED | 8 |
| CRITICAL_BACKUP_DISABLED | 8 |
| EMBEDDED_SECRET | 7 |
| EXCESSIVE_ROLE_PRIVILEGE | 7 |
| PUBLIC_ADMIN_ACCESS | 10 |
| PUBLIC_SENSITIVE_STORAGE | 10 |
| UNENCRYPTED_SENSITIVE_STORAGE | 11 |

## Interpretation

The empty baseline measures the burden of missed findings. The reference baseline is a consistency check and an attainable ceiling for this simplified policy. A useful LLM study should report scores on clean, single and compound cases separately and compare remediation correctness alongside finding recall. No claim about frontier-model performance can be made until a real model run is completed.
