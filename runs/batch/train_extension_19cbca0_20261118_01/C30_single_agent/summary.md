# Single-agent serial batch

Split: train.

Method: single_agent.

Finished: 1/1. Original completed: 1. Full acceptance: 1.

One process per case, in the requested order. No batch repair or retry; existing Agent settings and same-session revisions are unchanged.

| Case | Original status | Gold | Report | Tools | Model calls | Input tokens | Output tokens | Total tokens | Seconds | Full pass |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [C30](C30/batch_case.json) | completed | 9/9 | passed | 6 | 9 | 120,108 | 2,442 | 122,550 | 25.88 | True |

Recorded totals: tool_calls=6; model_calls=9; input_tokens=120,108; output_tokens=2,442; total_tokens=122,550; seconds=25.88.
Batch wall time (including startup and scoring): 46.78 seconds.

Full acceptance requires exit code zero, original completed, existing gold acceptance and separate report acceptance. Missing answers have gold N/A, not zero accuracy. Missing stats are not treated as known zero usage. Totals include only recorded stats; failed/in-flight requests may have unknown additional usage. Structured gold and targeted report checks are not unrestricted semantic grading or a stability estimate.
