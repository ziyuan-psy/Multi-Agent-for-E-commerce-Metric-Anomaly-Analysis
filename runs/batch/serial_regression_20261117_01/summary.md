# Single-agent serial batch

Finished: 8/8. Original completed: 3. Full acceptance: 2.

One process per case, in the requested order. No batch repair or retry; existing Agent settings and same-session revisions are unchanged.

| Case | Original status | Gold | Report | Tools | Model calls | Input tokens | Output tokens | Total tokens | Seconds | Full pass |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [C01](C01/batch_case.json) | completed | 6/9 | passed | 4 | 5 | 57,238 | 853 | 58,091 | 12.9 | False |
| [C06](C06/batch_case.json) | failed_checks | 6/9 | failed | 6 | 9 | 118,208 | 3,534 | 121,742 | 24.25 | False |
| [C07](C07/batch_case.json) | failed_checks | 6/9 | failed | 5 | 8 | 97,989 | 3,098 | 101,087 | 21.78 | False |
| [C11](C11/batch_case.json) | failed_checks | 6/9 | failed | 5 | 8 | 89,849 | 2,699 | 92,548 | 22.21 | False |
| [C18](C18/batch_case.json) | failed_checks | 7/9 | passed | 6 | 9 | 120,327 | 3,560 | 123,887 | 26.1 | False |
| [C21](C21/batch_case.json) | completed | 9/9 | passed | 5 | 7 | 81,509 | 2,502 | 84,011 | 19.86 | True |
| [C41](C41/batch_case.json) | failed_checks | 9/9 | failed | 3 | 6 | 61,093 | 1,972 | 63,065 | 16.77 | False |
| [C46](C46/batch_case.json) | completed | 9/9 | passed | 2 | 4 | 34,861 | 2,003 | 36,864 | 14.99 | True |

Recorded totals: tool_calls=36; model_calls=56; input_tokens=661,074; output_tokens=20,221; total_tokens=681,295; seconds=158.86.
Batch wall time (including startup and scoring): 287.97 seconds.

Full acceptance requires exit code zero, original completed, existing gold acceptance and separate report acceptance. Missing answers have gold N/A, not zero accuracy. Missing stats are not treated as known zero usage. Totals include only recorded stats; failed/in-flight requests may have unknown additional usage. Structured gold and targeted report checks are not unrestricted semantic grading or a stability estimate.
