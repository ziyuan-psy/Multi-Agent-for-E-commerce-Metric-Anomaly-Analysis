# Single-agent serial batch

Finished: 5/5. Original completed: 4. Full acceptance: 4.

One process per case, in the requested order. No batch repair or retry; existing Agent settings and same-session revisions are unchanged.

| Case | Original status | Gold | Report | Tools | Model calls | Input tokens | Output tokens | Total tokens | Seconds | Full pass |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [C01](C01/batch_case.json) | completed | 9/9 | passed | 3 | 4 | 40,030 | 1,263 | 41,293 | 22.66 | True |
| [C07](C07/batch_case.json) | failed_checks | 9/9 | failed | 3 | 6 | 67,257 | 2,615 | 69,872 | 37.24 | False |
| [C11](C11/batch_case.json) | completed | 9/9 | passed | 3 | 5 | 50,278 | 1,574 | 51,852 | 25.07 | True |
| [C18](C18/batch_case.json) | completed | 9/9 | passed | 4 | 6 | 69,978 | 2,191 | 72,169 | 31.45 | True |
| [C46](C46/batch_case.json) | completed | 9/9 | passed | 3 | 5 | 50,376 | 1,898 | 52,274 | 27.05 | True |

Recorded totals: tool_calls=16; model_calls=26; input_tokens=277,919; output_tokens=9,541; total_tokens=287,460; seconds=143.47.
Batch wall time (including startup and scoring): 284.92 seconds.

Full acceptance requires exit code zero, original completed, existing gold acceptance and separate report acceptance. Missing answers have gold N/A, not zero accuracy. Missing stats are not treated as known zero usage. Totals include only recorded stats; failed/in-flight requests may have unknown additional usage. Structured gold and targeted report checks are not unrestricted semantic grading or a stability estimate.
