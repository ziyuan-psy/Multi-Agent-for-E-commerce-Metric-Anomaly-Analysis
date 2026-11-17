# C18 offline evaluation

US revenue is down this week. Did we lose traffic?

Original status: failed_checks. Structured gold: 4/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 7 |
| model_calls | 10 |
| input_tokens | 112,892 |
| output_tokens | 5,410 |
| total_tokens | 118,302 |
| seconds | 44.36 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 41157.2577777778 | 41619.68625 | False |
| comparison_period_value | 42195.43999999998 | 42195.44 | True |
| current_period_value | 37457.83000000003 | 37457.83 | True |
| root_cause_type | channel_traffic_drop | funnel_conversion_drop | False |
| main_driver.dimension | traffic_source | browser | False |
| main_driver.value | Organic | Chrome | False |
| hypothesis_check.verdict | supported | rejected | False |

Runtime checks:
- Leave calendar statements to the code-generated country/time check; remove them from model prose.
- Channel contribution evidence must reconcile with headline totals and current-minus-baseline deltas.
- Channel contribution evidence does not reconcile with the overall current/comparison/baseline totals.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
