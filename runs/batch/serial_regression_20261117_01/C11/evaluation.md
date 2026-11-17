# C11 offline evaluation

Why did US revenue drop sharply compared with last week?

Original status: failed_checks. Structured gold: 6/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 5 |
| model_calls | 8 |
| input_tokens | 89,849 |
| output_tokens | 2,699 |
| total_tokens | 92,548 |
| seconds | 22.21 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 41619.68625000006 | 41619.68625 | True |
| comparison_period_value | 42195.440000000046 | 42195.44 | True |
| current_period_value | 31027.979999999985 | 31027.98 | True |
| root_cause_type | funnel_conversion_drop | channel_traffic_drop | False |
| main_driver.dimension | revenue_decomposition | traffic_source | False |
| main_driver.value | orders | Search | False |
| hypothesis_check.verdict | not_applicable | None | True |

Runtime checks:
- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: conclusion. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.
- A conversion-drop cause needs browser evidence: call get_sessions(country, dimension='browser'), inspect current/comparison plus eight baseline weeks, and identify the affected browser.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
