# C07 offline evaluation

US revenue is up this week. Did Google search traffic grow?

Original status: failed_checks. Structured gold: 8/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 2 |
| model_calls | 5 |
| input_tokens | 49,362 |
| output_tokens | 3,672 |
| total_tokens | 53,034 |
| seconds | 43.02 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 41619.68625000006 | 41619.68625 | True |
| comparison_period_value | 42195.440000000046 | 42195.44 | True |
| current_period_value | 46074.17000000004 | 46074.17 | True |
| root_cause_type | channel_traffic_drop | channel_traffic_spike | False |
| main_driver.dimension | traffic_source | traffic_source | True |
| main_driver.value | Email | Email | True |
| hypothesis_check.verdict | rejected | rejected | True |

Runtime checks:
- Session evidence does not support the claimed traffic change versus its eight-week mean. Call get_sessions(country, dimension='browser') if not already available. Revise root_cause_type, main_driver.dimension and main_driver.value, not just the prose. A browser conversion loss uses root_cause_type='funnel_conversion_drop', main_driver.dimension='browser' and the affected browser name from the observed data; a revenue channel's contribution is not the browser mechanism.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
