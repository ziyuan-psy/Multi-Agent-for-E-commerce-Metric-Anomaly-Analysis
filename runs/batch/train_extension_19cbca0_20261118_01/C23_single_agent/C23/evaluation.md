# C23 offline evaluation

Total revenue dropped this week while orders held up. Did we cut prices?

Original status: failed_checks. Structured gold: 6/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 3 |
| model_calls | 6 |
| input_tokens | 63,535 |
| output_tokens | 2,974 |
| total_tokens | 66,509 |
| seconds | 27.27 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 184217.05000000042 | 184217.05 | True |
| comparison_period_value | 190945.27000000057 | 190945.27 | True |
| current_period_value | 159791.20000000027 | 159791.2 | True |
| root_cause_type | channel_traffic_drop | aov_drop_basket_size | False |
| main_driver.dimension | traffic_source | revenue_decomposition | False |
| main_driver.value | Search | units_per_order | False |
| hypothesis_check.verdict | rejected | rejected | True |

Runtime checks:
- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: hypothesis explanation. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.
- Session evidence does not support the claimed traffic change versus its eight-week mean. Call get_sessions(country, dimension='browser') if not already available. Revise root_cause_type, main_driver.dimension and main_driver.value, not just the prose. A browser conversion loss uses root_cause_type='funnel_conversion_drop', main_driver.dimension='browser' and the affected browser name from the observed data; a revenue channel's contribution is not the browser mechanism.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
