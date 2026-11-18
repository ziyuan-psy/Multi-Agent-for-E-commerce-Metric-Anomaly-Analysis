# C44 offline evaluation

Why did Brazil's conversion rate decline this week?

Original status: completed. Structured gold: 9/9. Acceptance passed: True.

| Measure | Value |
| --- | ---: |
| tool_calls | 3 |
| model_calls | 4 |
| input_tokens | 37,217 |
| output_tokens | 930 |
| total_tokens | 38,147 |
| seconds | 12.2 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | conversion_rate | conversion_rate | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 0.2698391507700933 | 0.269839 | True |
| comparison_period_value | 0.27031019202363366 | 0.27031 | True |
| current_period_value | 0.2223918575063613 | 0.222392 | True |
| root_cause_type | mix_shift | mix_shift | True |
| main_driver.dimension | session_source | session_source | True |
| main_driver.value | YouTube | YouTube | True |
| hypothesis_check.verdict | not_applicable | None | True |

Runtime checks:

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
