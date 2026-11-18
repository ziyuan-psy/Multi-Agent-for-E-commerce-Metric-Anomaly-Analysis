# C18 offline evaluation

US revenue is down this week. Did we lose traffic?

Original status: failed_checks. Structured gold: 5/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 7 |
| model_calls | 10 |
| input_tokens | 135,986 |
| output_tokens | 3,840 |
| total_tokens | 139,826 |
| seconds | 35.43 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 41619.68625000006 | 41619.68625 | True |
| comparison_period_value | 42195.440000000046 | 42195.44 | True |
| current_period_value | 37457.83000000002 | 37457.83 | True |
| root_cause_type | channel_traffic_drop | funnel_conversion_drop | False |
| main_driver.dimension | traffic_source | browser | False |
| main_driver.value | Search | Chrome | False |
| hypothesis_check.verdict | supported | rejected | False |

Runtime checks:
- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: hypothesis explanation. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.
- Session evidence does not support the claimed traffic change versus its eight-week mean. Call get_sessions(country, dimension='browser') and inspect conversion before deciding the cause.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
