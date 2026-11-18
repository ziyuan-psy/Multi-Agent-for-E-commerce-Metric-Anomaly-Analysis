# C14 offline evaluation

Why is China's revenue down so much this week?

Original status: completed. Structured gold: 9/9. Acceptance passed: True.

| Measure | Value |
| --- | ---: |
| tool_calls | 3 |
| model_calls | 5 |
| input_tokens | 50,826 |
| output_tokens | 1,499 |
| total_tokens | 52,325 |
| seconds | 18.32 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 62682.32125000001 | 62682.32125 | True |
| comparison_period_value | 67689.88999999996 | 67689.89 | True |
| current_period_value | 54783.25000000009 | 54783.25 | True |
| root_cause_type | channel_traffic_drop | channel_traffic_drop | True |
| main_driver.dimension | traffic_source | traffic_source | True |
| main_driver.value | Search | Search | True |
| hypothesis_check.verdict | not_applicable | None | True |

Runtime checks:

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
