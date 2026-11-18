# Single-agent serial batch

Finished: 1/1. Original completed: 0. Full acceptance: 0.

One process per case, in the requested order. No batch repair or retry; existing Agent settings and same-session revisions are unchanged.

| Case | Original status | Gold | Report | Tools | Model calls | Input tokens | Output tokens | Total tokens | Seconds | Full pass |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [C07](C07/batch_case.json) | failed_checks | 8/9 | passed | 2 | 5 | 49,362 | 3,672 | 53,034 | 43.02 | False |

Recorded totals: tool_calls=2; model_calls=5; input_tokens=49,362; output_tokens=3,672; total_tokens=53,034; seconds=43.02.
Batch wall time (including startup and scoring): 72.59 seconds.

Full acceptance requires exit code zero, original completed, existing gold acceptance and separate report acceptance. Missing answers have gold N/A, not zero accuracy. Missing stats are not treated as known zero usage. Totals include only recorded stats; failed/in-flight requests may have unknown additional usage. Structured gold and targeted report checks are not unrestricted semantic grading or a stability estimate.
