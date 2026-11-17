# C18 offline evaluation

US revenue is down this week. Did we lose traffic?

Original status: failed_checks. Structured gold: 6/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 7 |
| model_calls | 10 |
| input_tokens | 127,606 |
| output_tokens | 4,270 |
| total_tokens | 131,876 |
| seconds | 37.23 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 41619.68625000006 | 41619.68625 | True |
| comparison_period_value | 42195.440000000046 | 42195.44 | True |
| current_period_value | 37457.83000000002 | 37457.83 | True |
| root_cause_type | mix_shift | funnel_conversion_drop | False |
| main_driver.dimension | traffic_source | browser | False |
| main_driver.value | Search | Chrome | False |
| hypothesis_check.verdict | rejected | rejected | True |

Runtime checks:
- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: conclusion, hypothesis explanation. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.
- mix_shift in this task concerns ratio denominator weights; investigate the mechanism of the additive metric instead.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
