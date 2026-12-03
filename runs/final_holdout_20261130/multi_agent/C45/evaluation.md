# C45 offline evaluation

China's conversion rate dropped this week. Did Google search (Adwords) conversion get worse?

Original status: completed. Structured gold: 9/9. Acceptance passed: True.

| Measure | Value |
| --- | ---: |
| tool_calls | 3 |
| model_calls | 5 |
| input_tokens | 41,038 |
| output_tokens | 1,164 |
| total_tokens | 42,202 |
| seconds | 12.84 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | conversion_rate | conversion_rate | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 0.28759006125351205 | 0.28759 | True |
| comparison_period_value | 0.2878017789072427 | 0.287802 | True |
| current_period_value | 0.24853645556146886 | 0.248536 | True |
| root_cause_type | mix_shift | mix_shift | True |
| main_driver.dimension | session_source | session_source | True |
| main_driver.value | YouTube | YouTube | True |
| hypothesis_check.verdict | rejected | rejected | True |

Runtime checks:

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
