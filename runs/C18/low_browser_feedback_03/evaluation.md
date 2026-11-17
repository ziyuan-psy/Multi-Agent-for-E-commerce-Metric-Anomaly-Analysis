# C18 offline evaluation

US revenue is down this week. Did we lose traffic?

Original status: failed_checks. Structured gold: 6/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 5 |
| model_calls | 8 |
| input_tokens | 95,001 |
| output_tokens | 3,792 |
| total_tokens | 98,793 |
| seconds | 35.44 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 41619.68625000006 | 41619.68625 | True |
| comparison_period_value | 42195.440000000046 | 42195.44 | True |
| current_period_value | 37457.83000000002 | 37457.83 | True |
| root_cause_type | channel_traffic_drop | funnel_conversion_drop | False |
| main_driver.dimension | traffic_source | browser | False |
| main_driver.value | Search | Chrome | False |
| hypothesis_check.verdict | rejected | rejected | True |

Runtime checks:
- Session evidence does not support the claimed traffic change versus its eight-week mean. Call get_sessions(country, dimension='browser') and inspect conversion before deciding the cause.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
