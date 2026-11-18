# Single-agent serial batch

Finished: 1/1. Original completed: 1. Full acceptance: 1.

One process per case, in the requested order. No batch repair or retry; existing Agent settings and same-session revisions are unchanged.

| Case | Original status | Gold | Report | Tools | Model calls | Input tokens | Output tokens | Total tokens | Seconds | Full pass |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [C36](C36/batch_case.json) | completed | 9/9 | passed | 4 | 5 | 48,169 | 898 | 49,067 | 14.58 | True |

Recorded totals: tool_calls=4; model_calls=5; input_tokens=48,169; output_tokens=898; total_tokens=49,067; seconds=14.58.
Batch wall time (including startup and scoring): 27.82 seconds.

Full acceptance requires exit code zero, original completed, existing gold acceptance and separate report acceptance. Missing answers have gold N/A, not zero accuracy. Missing stats are not treated as known zero usage. Totals include only recorded stats; failed/in-flight requests may have unknown additional usage. Structured gold and targeted report checks are not unrestricted semantic grading or a stability estimate.
