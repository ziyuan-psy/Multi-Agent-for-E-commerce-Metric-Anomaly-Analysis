# Single-agent serial batch

Finished: 2/2. Original completed: 1. Full acceptance: 1.

One process per case, in the requested order. No batch repair or retry; existing Agent settings and same-session revisions are unchanged.

| Case | Original status | Gold | Report | Tools | Model calls | Input tokens | Output tokens | Total tokens | Seconds | Full pass |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [C01](C01/batch_case.json) | completed | 9/9 | passed | 3 | 4 | 39,730 | 960 | 40,690 | 13.21 | True |
| [C41](C41/batch_case.json) | stopped | 9/9 | failed | 8 | 10 | 123,487 | 1,783 | 125,270 | 24.98 | False |

Recorded totals: tool_calls=11; model_calls=14; input_tokens=163,217; output_tokens=2,743; total_tokens=165,960; seconds=38.19.
Batch wall time (including startup and scoring): 67.64 seconds.

Full acceptance requires exit code zero, original completed, existing gold acceptance and separate report acceptance. Missing answers have gold N/A, not zero accuracy. Missing stats are not treated as known zero usage. Totals include only recorded stats; failed/in-flight requests may have unknown additional usage. Structured gold and targeted report checks are not unrestricted semantic grading or a stability estimate.
