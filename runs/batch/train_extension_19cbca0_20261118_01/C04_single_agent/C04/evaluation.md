# C04 offline evaluation

The US return rate looks high this week. What is causing it?

Original status: completed. Structured gold: 9/9. Acceptance passed: True.

| Measure | Value |
| --- | ---: |
| tool_calls | 4 |
| model_calls | 6 |
| input_tokens | 63,994 |
| output_tokens | 2,143 |
| total_tokens | 66,137 |
| seconds | 24.87 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | return_rate | return_rate | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 0.08170336155423741 | 0.081703 | True |
| comparison_period_value | 0.07361111111111111 | 0.073611 | True |
| current_period_value | 0.10504201680672269 | 0.105042 | True |
| root_cause_type | category_return_spike | category_return_spike | True |
| main_driver.dimension | category | category | True |
| main_driver.value | Sweaters | Sweaters | True |
| hypothesis_check.verdict | not_applicable | None | True |

Runtime checks:

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
