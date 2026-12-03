# C12 offline evaluation

Brazil's revenue fell this week. Is it because conversion got worse?

Original status: failed_checks. Structured gold: 8/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 4 |
| model_calls | 7 |
| input_tokens | 78,911 |
| output_tokens | 3,761 |
| total_tokens | 82,672 |
| seconds | 30.93 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 27004.906249999978 | 27004.90625 | True |
| comparison_period_value | 27319.889999999985 | 27319.89 | True |
| current_period_value | 23488.38999999999 | 23488.39 | True |
| root_cause_type | channel_traffic_drop | channel_traffic_drop | True |
| main_driver.dimension | traffic_source | traffic_source | True |
| main_driver.value | Facebook | Facebook | True |
| hypothesis_check.verdict | supported | rejected | False |

Runtime checks:
- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: hypothesis explanation. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
