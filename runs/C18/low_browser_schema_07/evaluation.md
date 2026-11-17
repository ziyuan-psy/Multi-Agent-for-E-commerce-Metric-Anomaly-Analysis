# C18 offline evaluation

US revenue is down this week. Did we lose traffic?

Original status: completed. Structured gold: 9/9. Acceptance passed: True.

| Measure | Value |
| --- | ---: |
| tool_calls | 5 |
| model_calls | 8 |
| input_tokens | 93,984 |
| output_tokens | 3,516 |
| total_tokens | 97,500 |
| seconds | 37.68 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 41619.68625000006 | 41619.68625 | True |
| comparison_period_value | 42195.440000000046 | 42195.44 | True |
| current_period_value | 37457.83000000002 | 37457.83 | True |
| root_cause_type | funnel_conversion_drop | funnel_conversion_drop | True |
| main_driver.dimension | browser | browser | True |
| main_driver.value | Chrome | Chrome | True |
| hypothesis_check.verdict | rejected | rejected | True |

Runtime checks:

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
