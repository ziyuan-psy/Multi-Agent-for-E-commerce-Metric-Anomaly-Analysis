# Single-agent serial batch

Split: train.

Method: single_agent.

Finished: 1/1. Original completed: 1. Full acceptance: 1.

One process per case, in the requested order. No batch repair or retry; existing Agent settings and same-session revisions are unchanged.

| Case | Original status | Gold | Report | Tools | Model calls | Input tokens | Output tokens | Total tokens | Seconds | Full pass |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [C44](C44/batch_case.json) | completed | 9/9 | passed | 3 | 4 | 37,217 | 930 | 38,147 | 12.2 | True |

Recorded totals: tool_calls=3; model_calls=4; input_tokens=37,217; output_tokens=930; total_tokens=38,147; seconds=12.2.
Batch wall time (including startup and scoring): 32.47 seconds.

Full acceptance requires exit code zero, original completed, existing gold acceptance and separate report acceptance. Missing answers have gold N/A, not zero accuracy. Missing stats are not treated as known zero usage. Totals include only recorded stats; failed/in-flight requests may have unknown additional usage. Structured gold and targeted report checks are not unrestricted semantic grading or a stability estimate.
