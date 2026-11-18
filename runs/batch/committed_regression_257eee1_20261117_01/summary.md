# Single-agent serial batch

Finished: 8/8. Original completed: 5. Full acceptance: 5.

One process per case, in the requested order. No batch repair or retry; existing Agent settings and same-session revisions are unchanged.

| Case | Original status | Gold | Report | Tools | Model calls | Input tokens | Output tokens | Total tokens | Seconds | Full pass |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [C01](C01/batch_case.json) | completed | 9/9 | passed | 3 | 4 | 40,030 | 832 | 40,862 | 13.62 | True |
| [C06](C06/batch_case.json) | failed_checks | 9/9 | failed | 3 | 6 | 67,817 | 2,439 | 70,256 | 25.38 | False |
| [C07](C07/batch_case.json) | completed | 9/9 | passed | 4 | 6 | 62,035 | 1,986 | 64,021 | 21.22 | True |
| [C11](C11/batch_case.json) | completed | 9/9 | passed | 3 | 4 | 38,771 | 1,623 | 40,394 | 16.24 | True |
| [C18](C18/batch_case.json) | completed | 9/9 | passed | 4 | 6 | 69,654 | 2,236 | 71,890 | 22.87 | True |
| [C21](C21/batch_case.json) | failed_checks | 6/9 | passed | 3 | 6 | 62,699 | 2,297 | 64,996 | 24.23 | False |
| [C41](C41/batch_case.json) | completed | 9/9 | passed | 3 | 5 | 49,807 | 1,664 | 51,471 | 19.28 | True |
| [C46](C46/batch_case.json) | failed_checks | 9/9 | failed | 3 | 6 | 65,072 | 2,424 | 67,496 | 25.06 | False |

Recorded totals: tool_calls=26; model_calls=43; input_tokens=455,885; output_tokens=15,501; total_tokens=471,386; seconds=167.9.
Batch wall time (including startup and scoring): 379.11 seconds.

Full acceptance requires exit code zero, original completed, existing gold acceptance and separate report acceptance. Missing answers have gold N/A, not zero accuracy. Missing stats are not treated as known zero usage. Totals include only recorded stats; failed/in-flight requests may have unknown additional usage. Structured gold and targeted report checks are not unrestricted semantic grading or a stability estimate.
