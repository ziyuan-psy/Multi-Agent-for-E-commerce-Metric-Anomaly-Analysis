# Single-agent serial batch

Finished: 1/1. Original completed: 0. Full acceptance: 0.

One process per case, in the requested order. No batch repair or retry; existing Agent settings and same-session revisions are unchanged.

| Case | Original status | Gold | Report | Tools | Model calls | Input tokens | Output tokens | Total tokens | Seconds | Full pass |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [C26](C26/batch_case.json) | failed_checks | 9/9 | failed | 6 | 9 | 129,038 | 2,396 | 131,434 | 27.12 | False |

Recorded totals: tool_calls=6; model_calls=9; input_tokens=129,038; output_tokens=2,396; total_tokens=131,434; seconds=27.12.
Batch wall time (including startup and scoring): 39.75 seconds.

Full acceptance requires exit code zero, original completed, existing gold acceptance and separate report acceptance. Missing answers have gold N/A, not zero accuracy. Missing stats are not treated as known zero usage. Totals include only recorded stats; failed/in-flight requests may have unknown additional usage. Structured gold and targeted report checks are not unrestricted semantic grading or a stability estimate.
