# C25 offline evaluation

What explains the decline in Brazil's revenue this week?

Original status: failed_checks. Structured gold: 5/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 3 |
| model_calls | 6 |
| input_tokens | 68,192 |
| output_tokens | 2,864 |
| total_tokens | 71,056 |
| seconds | 20.02 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 27004.906249999978 | 27004.90625 | True |
| comparison_period_value | 27319.889999999985 | 27319.89 | True |
| current_period_value | 23154.00999999998 | 23154.01 | True |
| root_cause_type | funnel_conversion_drop | aov_drop_basket_size | False |
| main_driver.dimension | browser | revenue_decomposition | False |
| main_driver.value | unknown | units_per_order | False |
| hypothesis_check.verdict | supported | None | False |

Runtime checks:
- A conversion-drop cause needs browser evidence: call get_sessions(country, dimension='browser'), inspect current/comparison plus eight baseline weeks, and identify the affected browser.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
