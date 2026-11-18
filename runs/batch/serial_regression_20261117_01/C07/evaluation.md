# C07 offline evaluation

US revenue is up this week. Did Google search traffic grow?

Original status: failed_checks. Structured gold: 6/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 5 |
| model_calls | 8 |
| input_tokens | 97,989 |
| output_tokens | 3,098 |
| total_tokens | 101,087 |
| seconds | 21.78 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 41619.68625000006 | 41619.68625 | True |
| comparison_period_value | 42195.440000000046 | 42195.44 | True |
| current_period_value | 46074.17000000004 | 46074.17 | True |
| root_cause_type | mix_shift | channel_traffic_spike | False |
| main_driver.dimension | revenue_decomposition | traffic_source | False |
| main_driver.value | orders | Email | False |
| hypothesis_check.verdict | rejected | rejected | True |

Runtime checks:
- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: conclusion, hypothesis explanation. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.
- mix_shift concerns ratio denominator weights and is invalid for this additive metric. Read the existing browser period_summary and compare sessions with conversion-rate changes; do not repeat revenue queries.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
