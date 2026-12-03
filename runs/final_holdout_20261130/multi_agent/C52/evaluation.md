# C52 offline evaluation

China's revenue dropped sharply versus last week. What went wrong?

Original status: failed_checks. Structured gold: 7/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 3 |
| model_calls | 7 |
| input_tokens | 53,389 |
| output_tokens | 3,175 |
| total_tokens | 56,564 |
| seconds | 24.93 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | False | False | True |
| baseline_8p_mean | 62682.32125000001 | 62682.32125 | True |
| comparison_period_value | 67689.88999999996 | 67689.89 | True |
| current_period_value | 61756.539999999986 | 61756.54 | True |
| root_cause_type | no_anomaly | no_anomaly_calendar_effect | False |
| main_driver.dimension | None | None | True |
| main_driver.value | None | None | True |
| hypothesis_check.verdict | supported | None | False |

Runtime checks:
- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: conclusion. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
