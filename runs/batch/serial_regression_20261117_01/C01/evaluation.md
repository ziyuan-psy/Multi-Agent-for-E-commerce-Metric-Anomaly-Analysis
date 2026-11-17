# C01 offline evaluation

Why did the return rate rise noticeably this week compared with last week?

Original status: completed. Structured gold: 6/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 4 |
| model_calls | 5 |
| input_tokens | 57,238 |
| output_tokens | 853 |
| total_tokens | 58,091 |
| seconds | 12.9 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | return_rate | return_rate | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 0.08222568099903642 | 0.082226 | True |
| comparison_period_value | 0.07837087318728787 | 0.078371 | True |
| current_period_value | 0.10884136610277689 | 0.108841 | True |
| root_cause_type | mix_shift | category_return_spike | False |
| main_driver.dimension | country | category | False |
| main_driver.value | China | Jeans | False |
| hypothesis_check.verdict | not_applicable | None | True |

Runtime checks:

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
