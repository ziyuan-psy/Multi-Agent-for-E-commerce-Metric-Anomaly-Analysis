# Single-agent serial batch

Finished: 8/8. Original completed: 4. Full acceptance: 3.

One process per case, in the requested order. No batch repair or retry; existing Agent settings and same-session revisions are unchanged.

| Case | Original status | Gold | Report | Tools | Model calls | Input tokens | Output tokens | Total tokens | Seconds | Full pass |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [C01](C01/batch_case.json) | failed_checks | 9/9 | failed | 4 | 7 | 80,072 | 3,156 | 83,228 | 46.52 | False |
| [C06](C06/batch_case.json) | completed | 9/9 | passed | 3 | 6 | 63,910 | 2,051 | 65,961 | 27.86 | True |
| [C07](C07/batch_case.json) | failed_checks | 6/9 | passed | 3 | 6 | 66,252 | 3,458 | 69,710 | 42.46 | False |
| [C11](C11/batch_case.json) | failed_checks | 8/9 | passed | 3 | 6 | 66,096 | 2,401 | 68,497 | 37.81 | False |
| [C18](C18/batch_case.json) | failed_checks | 9/9 | failed | 4 | 7 | 83,189 | 3,036 | 86,225 | 44.01 | False |
| [C21](C21/batch_case.json) | completed | 9/9 | passed | 4 | 6 | 67,737 | 2,696 | 70,433 | 37.5 | True |
| [C41](C41/batch_case.json) | completed | 9/9 | passed | 3 | 4 | 37,069 | 955 | 38,024 | 18.05 | True |
| [C46](C46/batch_case.json) | completed | 8/9 | passed | 3 | 5 | 51,895 | 1,338 | 53,233 | 27.61 | False |

Recorded totals: tool_calls=27; model_calls=47; input_tokens=516,220; output_tokens=19,091; total_tokens=535,311; seconds=281.82.
Batch wall time (including startup and scoring): 536.07 seconds.

Full acceptance requires exit code zero, original completed, existing gold acceptance and separate report acceptance. Missing answers have gold N/A, not zero accuracy. Missing stats are not treated as known zero usage. Totals include only recorded stats; failed/in-flight requests may have unknown additional usage. Structured gold and targeted report checks are not unrestricted semantic grading or a stability estimate.
