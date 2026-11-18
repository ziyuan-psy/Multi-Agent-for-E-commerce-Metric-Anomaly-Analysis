# C41 offline evaluation

Why did the site-wide conversion rate drop this week? Did one channel's conversion get worse?

Original status: failed_checks. Structured gold: 9/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 4 |
| model_calls | 7 |
| input_tokens | 72,742 |
| output_tokens | 2,182 |
| total_tokens | 74,924 |
| seconds | 33.68 |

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
- Leave all session traffic weights and converted-session shares to code. In conclusion and hypothesis evidence describe only the source's OWN conversion-rate behavior. Session weight = source sessions / all sessions; converted-session share = source purchase sessions / all purchase sessions. These have different denominators and must not be substituted for each other.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
