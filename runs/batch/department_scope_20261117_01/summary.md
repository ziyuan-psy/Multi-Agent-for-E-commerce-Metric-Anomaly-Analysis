# Single-agent serial batch

Finished: 1/1. Original completed: 1. Full acceptance: 0.

One process per case, in the requested order. No batch repair or retry; existing Agent settings and same-session revisions are unchanged.

| Case | Original status | Gold | Report | Tools | Model calls | Input tokens | Output tokens | Total tokens | Seconds | Full pass |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [C26](C26/batch_case.json) | completed | 7/9 | passed | 3 | 5 | 48,805 | 2,062 | 50,867 | 19.4 | False |

Recorded totals: tool_calls=3; model_calls=5; input_tokens=48,805; output_tokens=2,062; total_tokens=50,867; seconds=19.4.
Batch wall time (including startup and scoring): 33.12 seconds.

Full acceptance requires exit code zero, original completed, existing gold acceptance and separate report acceptance. Missing answers have gold N/A, not zero accuracy. Missing stats are not treated as known zero usage. Totals include only recorded stats; failed/in-flight requests may have unknown additional usage. Structured gold and targeted report checks are not unrestricted semantic grading or a stability estimate.
