# C01 offline evaluation

Why did the return rate rise noticeably this week compared with last week?

Original status: stopped. Structured gold: N/A (no answer). Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 1 |
| model_calls | 2 |
| input_tokens | 14,298 |
| output_tokens | 167 |
| total_tokens | 14,465 |
| seconds | 7.29 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | None | return_rate | None |
| anomaly_exists | None | True | None |
| baseline_8p_mean | None | 0.082226 | None |
| comparison_period_value | None | 0.078371 | None |
| current_period_value | None | 0.108841 | None |
| root_cause_type | None | category_return_spike | None |
| main_driver.dimension | None | category | None |
| main_driver.value | None | Jeans | None |
| hypothesis_check.verdict | None | None | None |

Runtime checks:
- TypeError: string indices must be integers, not 'str'

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
