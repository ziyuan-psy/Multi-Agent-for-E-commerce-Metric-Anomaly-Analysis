# C15 offline evaluation

Why did the UK's order count fall this week?

Original status: failed_checks. Structured gold: 7/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 3 |
| model_calls | 7 |
| input_tokens | 48,861 |
| output_tokens | 2,841 |
| total_tokens | 51,702 |
| seconds | 22.72 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | orders | orders | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 97.5 | 97.5 | True |
| comparison_period_value | 99 | 99 | True |
| current_period_value | 80 | 80 | True |
| root_cause_type | channel_traffic_drop | channel_traffic_drop | True |
| main_driver.dimension | session_source | traffic_source | False |
| main_driver.value | None | Search | False |
| hypothesis_check.verdict | not_applicable | None | True |

Runtime checks:
- A channel traffic cause needs current/comparison session and conversion evidence from events for session_source='None', with week_start; country totals are insufficient.
- Verifier: Missing session-level evidence to distinguish traffic vs. conversion. The recorded results do not include get_sessions(country) for United Kingdom; you need session-level data (sessions, purchase_sessions, conversion_rate) by week to support the proposed mechanism.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
