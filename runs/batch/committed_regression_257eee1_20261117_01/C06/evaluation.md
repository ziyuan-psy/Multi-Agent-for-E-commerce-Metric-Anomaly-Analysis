# C06 offline evaluation

Why did Brazil's revenue rise compared with last week? Was it caused by a drop in the Google channel?

Original status: failed_checks. Structured gold: 9/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 3 |
| model_calls | 6 |
| input_tokens | 67,817 |
| output_tokens | 2,439 |
| total_tokens | 70,256 |
| seconds | 25.38 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 27004.906249999978 | 27004.90625 | True |
| comparison_period_value | 27319.889999999985 | 27319.89 | True |
| current_period_value | 32069.519999999982 | 32069.52 | True |
| root_cause_type | channel_traffic_spike | channel_traffic_spike | True |
| main_driver.dimension | traffic_source | traffic_source | True |
| main_driver.value | Facebook | Facebook | True |
| hypothesis_check.verdict | rejected | rejected | True |

Runtime checks:
- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: hypothesis explanation. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
