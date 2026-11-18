# C10 offline evaluation

Why did South Korea's revenue jump this week?

Original status: completed. Structured gold: 9/9. Acceptance passed: True.

| Measure | Value |
| --- | ---: |
| tool_calls | 3 |
| model_calls | 4 |
| input_tokens | 39,108 |
| output_tokens | 1,103 |
| total_tokens | 40,211 |
| seconds | 13.95 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 9694.896249999996 | 9694.89625 | True |
| comparison_period_value | 9909.709999999995 | 9909.71 | True |
| current_period_value | 11030.619999999995 | 11030.62 | True |
| root_cause_type | channel_traffic_spike | channel_traffic_spike | True |
| main_driver.dimension | traffic_source | traffic_source | True |
| main_driver.value | Search | Search | True |
| hypothesis_check.verdict | not_applicable | None | True |

Runtime checks:

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
