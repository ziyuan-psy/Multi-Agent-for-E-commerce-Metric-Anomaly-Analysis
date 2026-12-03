# C49 offline evaluation

Belgium's return rate jumped this week. Is the site-wide return rate abnormal?

Original status: failed_checks. Structured gold: 2/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 4 |
| model_calls | 8 |
| input_tokens | 73,461 |
| output_tokens | 2,822 |
| total_tokens | 76,283 |
| seconds | 24.42 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | return_rate | return_rate | True |
| anomaly_exists | True | False | False |
| baseline_8p_mean | 0.1014697626539732 | 0.082226 | False |
| comparison_period_value | 0.08571428571428572 | 0.078371 | False |
| current_period_value | 0.3333333333333333 | 0.084583 | False |
| root_cause_type | mix_shift | no_anomaly | False |
| main_driver.dimension | country | None | False |
| main_driver.value | Belgium | None | False |
| hypothesis_check.verdict | not_applicable | None | True |

Runtime checks:
- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: hypothesis explanation. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.
- Country mix_shift contradicts the observed country rate/mix effects: own-rate changes exceed denominator-weight changes.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
