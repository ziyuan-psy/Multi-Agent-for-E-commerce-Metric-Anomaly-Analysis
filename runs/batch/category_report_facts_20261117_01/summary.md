# Single-agent serial batch

Finished: 1/1. Original completed: 1. Full acceptance: 1.

One process per case, in the requested order. No batch repair or retry; existing Agent settings and same-session revisions are unchanged.

| Case | Original status | Gold | Report | Tools | Model calls | Input tokens | Output tokens | Total tokens | Seconds | Full pass |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [C26](C26/batch_case.json) | completed | 9/9 | passed | 5 | 8 | 108,952 | 2,345 | 111,297 | 34.33 | True |

Recorded totals: tool_calls=5; model_calls=8; input_tokens=108,952; output_tokens=2,345; total_tokens=111,297; seconds=34.33.
Batch wall time (including startup and scoring): 47.21 seconds.

Full acceptance requires exit code zero, original completed, existing gold acceptance and separate report acceptance. Missing answers have gold N/A, not zero accuracy. Missing stats are not treated as known zero usage. Totals include only recorded stats; failed/in-flight requests may have unknown additional usage. Structured gold and targeted report checks are not unrestricted semantic grading or a stability estimate.
