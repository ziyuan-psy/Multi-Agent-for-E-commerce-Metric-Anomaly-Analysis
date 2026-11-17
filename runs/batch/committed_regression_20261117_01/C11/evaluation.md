# C11 offline evaluation

Why did US revenue drop sharply compared with last week?

Original status: failed_checks. Structured gold: 8/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 3 |
| model_calls | 6 |
| input_tokens | 66,096 |
| output_tokens | 2,401 |
| total_tokens | 68,497 |
| seconds | 37.81 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 41619.68625000006 | 41619.68625 | True |
| comparison_period_value | 42195.440000000046 | 42195.44 | True |
| current_period_value | 31027.979999999985 | 31027.98 | True |
| root_cause_type | channel_traffic_drop | channel_traffic_drop | True |
| main_driver.dimension | session_source | traffic_source | False |
| main_driver.value | Search | Search | True |
| hypothesis_check.verdict | not_applicable | None | True |

Runtime checks:
- A channel traffic cause needs current/comparison session and conversion evidence from events for session_source='Search', with week_start; country totals are insufficient.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
