# C19 offline evaluation

Why did Brazil's order count fall this week?

Original status: failed_checks. Structured gold: 6/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 4 |
| model_calls | 8 |
| input_tokens | 64,224 |
| output_tokens | 3,243 |
| total_tokens | 67,467 |
| seconds | 28.8 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | orders | orders | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 317.75 | 317.75 | True |
| comparison_period_value | 322 | 322 | True |
| current_period_value | 282 | 282 | True |
| root_cause_type | channel_traffic_drop | funnel_conversion_drop | False |
| main_driver.dimension | session_source | browser | False |
| main_driver.value | None | Safari | False |
| hypothesis_check.verdict | not_applicable | None | True |

Runtime checks:
- A channel traffic cause needs current/comparison session and conversion evidence from events for session_source='None', with week_start; country totals are insufficient.
- Verifier: Missing session-level traffic evidence to confirm channel-traffic drop (requires get_sessions for Brasil). The recorded results include get_orders but the corresponding get_sessions data is not available due to the failure/absence of a successful get_sessions query.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
