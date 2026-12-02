# C29 offline evaluation

Why did US revenue fall this week?

Original status: completed. Structured gold: 6/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 4 |
| model_calls | 7 |
| input_tokens | 85,942 |
| output_tokens | 2,635 |
| total_tokens | 88,577 |
| seconds | 21.77 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 41619.68625000006 | 41619.68625 | True |
| comparison_period_value | 42195.440000000046 | 42195.44 | True |
| current_period_value | 38007.15000000002 | 38007.15 | True |
| root_cause_type | funnel_conversion_drop | price_drop | False |
| main_driver.dimension | browser | category | False |
| main_driver.value | IE | Outerwear & Coats | False |
| hypothesis_check.verdict | not_applicable | None | True |

Runtime checks:

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
