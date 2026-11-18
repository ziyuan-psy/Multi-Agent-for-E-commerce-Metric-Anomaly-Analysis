# Single-agent serial batch

Split: train.

Method: sql_playbook.

Finished: 12/12. Original completed: 12. Full acceptance: 12.

One process per case, in the requested order. No batch repair or retry; existing Agent settings and same-session revisions are unchanged.

| Case | Original status | Gold | Report | Tools | Model calls | Input tokens | Output tokens | Total tokens | Seconds | Full pass |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [C01](C01/batch_case.json) | completed | 9/9 | passed | 4 | 0 | 0 | 0 | 0 | 0.32 | True |
| [C06](C06/batch_case.json) | completed | 9/9 | passed | 6 | 0 | 0 | 0 | 0 | 0.57 | True |
| [C07](C07/batch_case.json) | completed | 9/9 | passed | 6 | 0 | 0 | 0 | 0 | 0.58 | True |
| [C11](C11/batch_case.json) | completed | 9/9 | passed | 6 | 0 | 0 | 0 | 0 | 0.58 | True |
| [C18](C18/batch_case.json) | completed | 9/9 | passed | 6 | 0 | 0 | 0 | 0 | 0.56 | True |
| [C21](C21/batch_case.json) | completed | 9/9 | passed | 6 | 0 | 0 | 0 | 0 | 0.63 | True |
| [C26](C26/batch_case.json) | completed | 9/9 | passed | 7 | 0 | 0 | 0 | 0 | 0.68 | True |
| [C31](C31/batch_case.json) | completed | 9/9 | passed | 4 | 0 | 0 | 0 | 0 | 0.38 | True |
| [C36](C36/batch_case.json) | completed | 9/9 | passed | 4 | 0 | 0 | 0 | 0 | 0.35 | True |
| [C41](C41/batch_case.json) | completed | 9/9 | passed | 4 | 0 | 0 | 0 | 0 | 0.51 | True |
| [C46](C46/batch_case.json) | completed | 9/9 | passed | 6 | 0 | 0 | 0 | 0 | 0.54 | True |
| [C51](C51/batch_case.json) | completed | 9/9 | passed | 3 | 0 | 0 | 0 | 0 | 0.26 | True |

Recorded totals: tool_calls=62; model_calls=0; input_tokens=0; output_tokens=0; total_tokens=0; seconds=5.96.
Batch wall time (including startup and scoring): 39.07 seconds.

Full acceptance requires exit code zero, original completed, existing gold acceptance and separate report acceptance. Missing answers have gold N/A, not zero accuracy. Missing stats are not treated as known zero usage. Totals include only recorded stats; failed/in-flight requests may have unknown additional usage. Structured gold and targeted report checks are not unrestricted semantic grading or a stability estimate.
