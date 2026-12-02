# C09 offline evaluation

Total revenue grew strongly this week. Is China the reason?

Original status: failed_checks. Structured gold: 2/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 3 |
| model_calls | 7 |
| input_tokens | 62,707 |
| output_tokens | 3,597 |
| total_tokens | 66,304 |
| seconds | 26.25 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 62682.32125000001 | 184217.05 | False |
| comparison_period_value | 67689.88999999996 | 190945.27 | False |
| current_period_value | 67862.05999999997 | 202827.04 | False |
| root_cause_type | no_anomaly | channel_traffic_spike | False |
| main_driver.dimension | country | traffic_source | False |
| main_driver.value | China | Display | False |
| hypothesis_check.verdict | supported | rejected | False |

Runtime checks:
- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: conclusion, hypothesis explanation. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.
- An anomalous metric cannot use a no_anomaly label. Select a mechanism supported by the observed session/conversion changes.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
