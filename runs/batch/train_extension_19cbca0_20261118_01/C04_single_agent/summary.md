# Single-agent serial batch

Split: train.

Method: single_agent.

Finished: 1/1. Original completed: 1. Full acceptance: 1.

One process per case, in the requested order. No batch repair or retry; existing Agent settings and same-session revisions are unchanged.

| Case | Original status | Gold | Report | Tools | Model calls | Input tokens | Output tokens | Total tokens | Seconds | Full pass |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [C04](C04/batch_case.json) | completed | 9/9 | passed | 4 | 6 | 63,994 | 2,143 | 66,137 | 24.87 | True |

Recorded totals: tool_calls=4; model_calls=6; input_tokens=63,994; output_tokens=2,143; total_tokens=66,137; seconds=24.87.
Batch wall time (including startup and scoring): 47.45 seconds.

Full acceptance requires exit code zero, original completed, existing gold acceptance and separate report acceptance. Missing answers have gold N/A, not zero accuracy. Missing stats are not treated as known zero usage. Totals include only recorded stats; failed/in-flight requests may have unknown additional usage. Structured gold and targeted report checks are not unrestricted semantic grading or a stability estimate.
