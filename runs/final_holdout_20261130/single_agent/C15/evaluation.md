# C15 offline evaluation

Why did the UK's order count fall this week?

Original status: failed_checks. Structured gold: 7/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 3 |
| model_calls | 6 |
| input_tokens | 57,879 |
| output_tokens | 2,554 |
| total_tokens | 60,433 |
| seconds | 20.2 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | orders | orders | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 97.5 | 97.5 | True |
| comparison_period_value | 99 | 99 | True |
| current_period_value | 80 | 80 | True |
| root_cause_type | channel_traffic_drop | channel_traffic_drop | True |
| main_driver.dimension | session_source | traffic_source | False |
| main_driver.value | unknown | Search | False |
| hypothesis_check.verdict | not_applicable | None | True |

Runtime checks:
- A channel traffic cause needs current/comparison session and conversion evidence from events for session_source='unknown', with week_start; country totals are insufficient.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
