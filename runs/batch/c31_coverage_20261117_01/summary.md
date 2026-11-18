# Single-agent serial batch

Finished: 1/1. Original completed: 0. Full acceptance: 0.

One process per case, in the requested order. No batch repair or retry; existing Agent settings and same-session revisions are unchanged.

| Case | Original status | Gold | Report | Tools | Model calls | Input tokens | Output tokens | Total tokens | Seconds | Full pass |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [C31](C31/batch_case.json) | failed_checks | N/A | failed | 6 | 9 | 109,080 | 3,680 | 112,760 | 26.67 | False |

Recorded totals: tool_calls=6; model_calls=9; input_tokens=109,080; output_tokens=3,680; total_tokens=112,760; seconds=26.67.
Batch wall time (including startup and scoring): 40.98 seconds.

Full acceptance requires exit code zero, original completed, existing gold acceptance and separate report acceptance. Missing answers have gold N/A, not zero accuracy. Missing stats are not treated as known zero usage. Totals include only recorded stats; failed/in-flight requests may have unknown additional usage. Structured gold and targeted report checks are not unrestricted semantic grading or a stability estimate.
