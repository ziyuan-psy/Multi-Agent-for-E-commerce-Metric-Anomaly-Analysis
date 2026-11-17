# C11 offline evaluation

Why did US revenue drop sharply compared with last week?

Original status: completed. Structured gold: 9/9. Acceptance passed: True.

| Measure | Value |
| --- | ---: |
| tool_calls | 3 |
| model_calls | 5 |
| input_tokens | 50,278 |
| output_tokens | 1,574 |
| total_tokens | 51,852 |
| seconds | 25.07 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 41619.68625000006 | 41619.68625 | True |
| comparison_period_value | 42195.440000000046 | 42195.44 | True |
| current_period_value | 31027.979999999985 | 31027.98 | True |
| root_cause_type | channel_traffic_drop | channel_traffic_drop | True |
| main_driver.dimension | traffic_source | traffic_source | True |
| main_driver.value | Search | Search | True |
| hypothesis_check.verdict | not_applicable | None | True |

Runtime checks:

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
