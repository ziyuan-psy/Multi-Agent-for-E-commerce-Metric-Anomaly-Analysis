# C26 offline evaluation

Why did menswear (Men) revenue decline compared with last week?

Original status: failed_checks. Structured gold: 9/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 6 |
| model_calls | 9 |
| input_tokens | 129,038 |
| output_tokens | 2,396 |
| total_tokens | 131,434 |
| seconds | 27.12 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 97027.50374999981 | 97027.50375 | True |
| comparison_period_value | 98638.65999999979 | 98638.66 | True |
| current_period_value | 88585.87999999983 | 88585.88 | True |
| root_cause_type | price_drop | price_drop | True |
| main_driver.dimension | category | category | True |
| main_driver.value | Outerwear & Coats | Outerwear & Coats | True |
| hypothesis_check.verdict | not_applicable | None | True |

Runtime checks:
- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: conclusion. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
