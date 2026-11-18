# C18 offline evaluation

US revenue is down this week. Did we lose traffic?

Original status: failed_checks. Structured gold: 5/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 4 |
| model_calls | 7 |
| input_tokens | 76,115 |
| output_tokens | 4,850 |
| total_tokens | 80,965 |
| seconds | 56.22 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | False | True | False |
| baseline_8p_mean | 41619.68625000006 | 41619.68625 | True |
| comparison_period_value | 42195.440000000046 | 42195.44 | True |
| current_period_value | 37457.83000000002 | 37457.83 | True |
| root_cause_type | no_anomaly | funnel_conversion_drop | False |
| main_driver.dimension | None | browser | False |
| main_driver.value | None | Chrome | False |
| hypothesis_check.verdict | rejected | rejected | True |

Runtime checks:
- anomaly_exists must use the 5% change versus the eight-week baseline.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
