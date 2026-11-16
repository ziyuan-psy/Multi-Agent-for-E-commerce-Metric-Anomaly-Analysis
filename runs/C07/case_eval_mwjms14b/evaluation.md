# C07 offline evaluation

US revenue is up this week. Did Google search traffic grow?

Original status: completed. Structured gold: 9/9. Acceptance passed: True.

| Measure | Value |
| --- | ---: |
| tool_calls | 3 |
| model_calls | 4 |
| input_tokens | 30,068 |
| output_tokens | 2,184 |
| total_tokens | 32,252 |
| seconds | 21.04 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 41619.68625000006 | 41619.68625 | True |
| comparison_period_value | 42195.440000000046 | 42195.44 | True |
| current_period_value | 46074.17000000004 | 46074.17 | True |
| root_cause_type | channel_traffic_spike | channel_traffic_spike | True |
| main_driver.dimension | traffic_source | traffic_source | True |
| main_driver.value | Email | Email | True |
| hypothesis_check.verdict | rejected | rejected | True |

Runtime checks:

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
