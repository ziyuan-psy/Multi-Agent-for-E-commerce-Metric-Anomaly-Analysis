# Single-agent serial batch

Split: train.

Method: sql_playbook.

Finished: 1/1. Original completed: 1. Full acceptance: 1.

One process per case, in the requested order. No batch repair or retry; existing Agent settings and same-session revisions are unchanged.

| Case | Original status | Gold | Report | Tools | Model calls | Input tokens | Output tokens | Total tokens | Seconds | Full pass |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [C30](C30/batch_case.json) | completed | 9/9 | passed | 7 | 0 | 0 | 0 | 0 | 0.83 | True |

Recorded totals: tool_calls=7; model_calls=0; input_tokens=0; output_tokens=0; total_tokens=0; seconds=0.83.
Batch wall time (including startup and scoring): 4.31 seconds.

Full acceptance requires exit code zero, original completed, existing gold acceptance and separate report acceptance. Missing answers have gold N/A, not zero accuracy. Missing stats are not treated as known zero usage. Totals include only recorded stats; failed/in-flight requests may have unknown additional usage. Structured gold and targeted report checks are not unrestricted semantic grading or a stability estimate.
