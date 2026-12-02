# C29 offline evaluation

Why did US revenue fall this week?

Original status: failed_checks. Structured gold: 7/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 5 |
| model_calls | 9 |
| input_tokens | 85,304 |
| output_tokens | 3,122 |
| total_tokens | 88,426 |
| seconds | 27.5 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 41619.68625000006 | 41619.68625 | True |
| comparison_period_value | 42195.440000000046 | 42195.44 | True |
| current_period_value | 38007.15000000002 | 38007.15 | True |
| root_cause_type | price_drop | price_drop | True |
| main_driver.dimension | revenue_decomposition | category | False |
| main_driver.value | avg_unit_price | Outerwear & Coats | False |
| hypothesis_check.verdict | not_applicable | None | True |

Runtime checks:
- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: conclusion. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
