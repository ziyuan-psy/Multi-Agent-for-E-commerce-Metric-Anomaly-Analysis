# C19 offline evaluation

Why did Brazil's order count fall this week?

Original status: failed_checks. Structured gold: 6/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 3 |
| model_calls | 6 |
| input_tokens | 56,358 |
| output_tokens | 1,706 |
| total_tokens | 58,064 |
| seconds | 16.24 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | orders | orders | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 317.75 | 317.75 | True |
| comparison_period_value | 322 | 322 | True |
| current_period_value | 282 | 282 | True |
| root_cause_type | channel_traffic_drop | funnel_conversion_drop | False |
| main_driver.dimension | None | browser | False |
| main_driver.value | None | Safari | False |
| hypothesis_check.verdict | not_applicable | None | True |

Runtime checks:
- An anomaly report needs a main driver supported by a dimension breakdown; continue investigating.
- A channel traffic cause needs current/comparison session and conversion evidence from events for session_source=None, with week_start; country totals are insufficient.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
