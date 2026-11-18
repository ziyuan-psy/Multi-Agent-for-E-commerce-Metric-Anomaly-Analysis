# Single-agent serial batch

Split: train.

Method: single_agent.

Finished: 1/1. Original completed: 1. Full acceptance: 1.

One process per case, in the requested order. No batch repair or retry; existing Agent settings and same-session revisions are unchanged.

| Case | Original status | Gold | Report | Tools | Model calls | Input tokens | Output tokens | Total tokens | Seconds | Full pass |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [C14](C14/batch_case.json) | completed | 9/9 | passed | 3 | 5 | 50,826 | 1,499 | 52,325 | 18.32 | True |

Recorded totals: tool_calls=3; model_calls=5; input_tokens=50,826; output_tokens=1,499; total_tokens=52,325; seconds=18.32.
Batch wall time (including startup and scoring): 44.05 seconds.

Full acceptance requires exit code zero, original completed, existing gold acceptance and separate report acceptance. Missing answers have gold N/A, not zero accuracy. Missing stats are not treated as known zero usage. Totals include only recorded stats; failed/in-flight requests may have unknown additional usage. Structured gold and targeted report checks are not unrestricted semantic grading or a stability estimate.
