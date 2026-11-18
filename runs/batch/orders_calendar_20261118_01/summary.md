# Single-agent serial batch

Finished: 1/1. Original completed: 1. Full acceptance: 1.

One process per case, in the requested order. No batch repair or retry; existing Agent settings and same-session revisions are unchanged.

| Case | Original status | Gold | Report | Tools | Model calls | Input tokens | Output tokens | Total tokens | Seconds | Full pass |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [C51](C51/batch_case.json) | completed | 9/9 | passed | 2 | 4 | 35,252 | 1,073 | 36,325 | 15.33 | True |

Recorded totals: tool_calls=2; model_calls=4; input_tokens=35,252; output_tokens=1,073; total_tokens=36,325; seconds=15.33.
Batch wall time (including startup and scoring): 31.67 seconds.

Full acceptance requires exit code zero, original completed, existing gold acceptance and separate report acceptance. Missing answers have gold N/A, not zero accuracy. Missing stats are not treated as known zero usage. Totals include only recorded stats; failed/in-flight requests may have unknown additional usage. Structured gold and targeted report checks are not unrestricted semantic grading or a stability estimate.
