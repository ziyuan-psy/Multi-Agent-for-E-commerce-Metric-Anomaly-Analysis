# C41 offline evaluation

Why did the site-wide conversion rate drop this week? Did one channel's conversion get worse?

Original status: failed_checks. Structured gold: 9/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 3 |
| model_calls | 6 |
| input_tokens | 63,490 |
| output_tokens | 1,930 |
| total_tokens | 65,420 |
| seconds | 31.43 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | conversion_rate | conversion_rate | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 0.28340170012926147 | 0.283402 | True |
| comparison_period_value | 0.28371473005998665 | 0.283715 | True |
| current_period_value | 0.23848987108655617 | 0.23849 | True |
| root_cause_type | mix_shift | mix_shift | True |
| main_driver.dimension | session_source | session_source | True |
| main_driver.value | YouTube | YouTube | True |
| hypothesis_check.verdict | rejected | rejected | True |

Runtime checks:
- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: conclusion. Use the concrete name 'YouTube' as the subject. Delete role labels and rank adjectives before or after that name. Keep its queried session-share direction and own conversion behavior; do not change the categorical answer.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
