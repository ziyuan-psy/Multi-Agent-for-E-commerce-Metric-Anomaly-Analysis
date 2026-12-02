# C03 offline evaluation

Why did the women's department return rate go up this week?

Original status: completed. Structured gold: 8/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 5 |
| model_calls | 6 |
| input_tokens | 79,051 |
| output_tokens | 1,958 |
| total_tokens | 81,009 |
| seconds | 23.18 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | return_rate | return_rate | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 0.08222568099903642 | 0.083709 | True |
| comparison_period_value | 0.07837087318728787 | 0.080704 | True |
| current_period_value | 0.08873284391956592 | 0.096362 | False |
| root_cause_type | category_return_spike | category_return_spike | True |
| main_driver.dimension | category | category | True |
| main_driver.value | Swim | Swim | True |
| hypothesis_check.verdict | not_applicable | None | True |

Runtime checks:

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
