# Single-agent serial batch

Finished: 1/1. Original completed: 0. Full acceptance: 0.

One process per case, in the requested order. No batch repair or retry; existing Agent settings and same-session revisions are unchanged.

| Case | Original status | Gold | Report | Tools | Model calls | Input tokens | Output tokens | Total tokens | Seconds | Full pass |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [C41](C41/batch_case.json) | failed_checks | 9/9 | failed | 3 | 6 | 63,490 | 1,930 | 65,420 | 31.43 | False |

Recorded totals: tool_calls=3; model_calls=6; input_tokens=63,490; output_tokens=1,930; total_tokens=65,420; seconds=31.43.
Batch wall time (including startup and scoring): 47.29 seconds.

Full acceptance requires exit code zero, original completed, existing gold acceptance and separate report acceptance. Missing answers have gold N/A, not zero accuracy. Missing stats are not treated as known zero usage. Totals include only recorded stats; failed/in-flight requests may have unknown additional usage. Structured gold and targeted report checks are not unrestricted semantic grading or a stability estimate.
