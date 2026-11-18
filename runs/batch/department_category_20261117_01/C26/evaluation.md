# C26 offline evaluation

Why did menswear (Men) revenue decline compared with last week?

Original status: failed_checks. Structured gold: 6/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 6 |
| model_calls | 9 |
| input_tokens | 113,268 |
| output_tokens | 2,499 |
| total_tokens | 115,767 |
| seconds | 26.1 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 97027.50374999981 | 97027.50375 | True |
| comparison_period_value | 98638.65999999979 | 98638.66 | True |
| current_period_value | 88585.87999999983 | 88585.88 | True |
| root_cause_type | channel_traffic_drop | price_drop | False |
| main_driver.dimension | traffic_source | category | False |
| main_driver.value | Search | Outerwear & Coats | False |
| hypothesis_check.verdict | not_applicable | None | True |

Runtime checks:
- A channel traffic cause needs current/comparison session and conversion evidence from events for session_source='Adwords', with week_start; country totals are insufficient.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
