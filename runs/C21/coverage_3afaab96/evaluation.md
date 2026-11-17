# C21 offline evaluation

Why did Germany's revenue fall this week even though the order count looks about the same?

Original status: failed_checks. Structured gold: 5/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 4 |
| model_calls | 7 |
| input_tokens | 76,521 |
| output_tokens | 2,614 |
| total_tokens | 79,135 |
| seconds | 32.68 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 7656.364999999997 | 7656.365 | True |
| comparison_period_value | 7755.0599999999995 | 7755.06 | True |
| current_period_value | 6154.989999999999 | 6154.99 | True |
| root_cause_type | channel_traffic_drop | aov_drop_basket_size | False |
| main_driver.dimension | traffic_source | revenue_decomposition | False |
| main_driver.value | Search | units_per_order | False |
| hypothesis_check.verdict | supported | None | False |

Runtime checks:
- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: conclusion. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.
- Session evidence does not support the claimed traffic change versus its eight-week mean. Call get_sessions(country, dimension='browser') if not already available. Revise root_cause_type, main_driver.dimension and main_driver.value, not just the prose. A browser conversion loss uses root_cause_type='funnel_conversion_drop', main_driver.dimension='browser' and the affected browser name from the observed data; a revenue channel's contribution is not the browser mechanism.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
