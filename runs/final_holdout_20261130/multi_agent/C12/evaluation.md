# C12 offline evaluation

Brazil's revenue fell this week. Is it because conversion got worse?

Original status: completed. Structured gold: 9/9. Acceptance passed: True.

| Measure | Value |
| --- | ---: |
| tool_calls | 3 |
| model_calls | 7 |
| input_tokens | 57,100 |
| output_tokens | 3,068 |
| total_tokens | 60,168 |
| seconds | 24.35 |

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
| hypothesis_check.verdict | rejected | rejected | True |

Runtime checks:

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
