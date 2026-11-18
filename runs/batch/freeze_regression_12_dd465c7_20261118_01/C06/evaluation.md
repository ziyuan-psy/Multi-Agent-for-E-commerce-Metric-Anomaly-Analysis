# C06 offline evaluation

Why did Brazil's revenue rise compared with last week? Was it caused by a drop in the Google channel?

Original status: completed. Structured gold: 9/9. Acceptance passed: True.

| Measure | Value |
| --- | ---: |
| tool_calls | 3 |
| model_calls | 4 |
| input_tokens | 39,216 |
| output_tokens | 1,702 |
| total_tokens | 40,918 |
| seconds | 26.99 |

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

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
