# C03 offline evaluation

Why did the women's department return rate go up this week?

Original status: stopped. Structured gold: N/A (no answer). Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 0 |
| model_calls | 0 |
| input_tokens | 0 |
| output_tokens | 0 |
| total_tokens | 0 |
| seconds | 0.14 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | None | return_rate | None |
| anomaly_exists | None | True | None |
| baseline_8p_mean | None | 0.083709 | None |
| comparison_period_value | None | 0.080704 | None |
| current_period_value | None | 0.096362 | None |
| root_cause_type | None | category_return_spike | None |
| main_driver.dimension | None | category | None |
| main_driver.value | None | Swim | None |
| hypothesis_check.verdict | None | None | None |

Runtime checks:
- ValueError: This minimal playbook supports department scope for revenue only.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
