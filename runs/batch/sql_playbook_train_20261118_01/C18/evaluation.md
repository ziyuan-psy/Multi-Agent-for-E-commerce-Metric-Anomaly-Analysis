# C18 offline evaluation

US revenue is down this week. Did we lose traffic?

Original status: completed. Structured gold: 9/9. Acceptance passed: True.

| Measure | Value |
| --- | ---: |
| tool_calls | 6 |
| model_calls | 0 |
| input_tokens | 0 |
| output_tokens | 0 |
| total_tokens | 0 |
| seconds | 0.56 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 41619.68625000002 | 41619.68625 | True |
| comparison_period_value | 42195.43999999998 | 42195.44 | True |
| current_period_value | 37457.83000000003 | 37457.83 | True |
| root_cause_type | funnel_conversion_drop | funnel_conversion_drop | True |
| main_driver.dimension | browser | browser | True |
| main_driver.value | Chrome | Chrome | True |
| hypothesis_check.verdict | rejected | rejected | True |

Runtime checks:

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
