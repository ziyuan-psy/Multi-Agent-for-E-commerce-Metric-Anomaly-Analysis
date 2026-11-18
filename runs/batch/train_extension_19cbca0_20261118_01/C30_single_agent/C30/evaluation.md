# C30 offline evaluation

Why did womenswear (Women) revenue drop this week?

Original status: completed. Structured gold: 9/9. Acceptance passed: True.

| Measure | Value |
| --- | ---: |
| tool_calls | 6 |
| model_calls | 9 |
| input_tokens | 120,108 |
| output_tokens | 2,442 |
| total_tokens | 122,550 |
| seconds | 25.88 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 87189.54624999988 | 87189.54625 | True |
| comparison_period_value | 92306.60999999977 | 92306.61 | True |
| current_period_value | 78947.19 | 78947.19 | True |
| root_cause_type | price_drop | price_drop | True |
| main_driver.dimension | category | category | True |
| main_driver.value | Jeans | Jeans | True |
| hypothesis_check.verdict | not_applicable | None | True |

Runtime checks:

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
