# Single-agent serial batch

Finished: 12/12. Original completed: 12. Full acceptance: 12.

One process per case, in the requested order. No batch repair or retry; existing Agent settings and same-session revisions are unchanged.

| Case | Original status | Gold | Report | Tools | Model calls | Input tokens | Output tokens | Total tokens | Seconds | Full pass |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [C01](C01/batch_case.json) | completed | 9/9 | passed | 3 | 4 | 40,122 | 856 | 40,978 | 16.46 | True |
| [C06](C06/batch_case.json) | completed | 9/9 | passed | 3 | 4 | 39,216 | 1,702 | 40,918 | 26.99 | True |
| [C07](C07/batch_case.json) | completed | 9/9 | passed | 3 | 5 | 53,157 | 1,859 | 55,016 | 29.67 | True |
| [C11](C11/batch_case.json) | completed | 9/9 | passed | 3 | 5 | 50,803 | 1,642 | 52,445 | 23.72 | True |
| [C18](C18/batch_case.json) | completed | 9/9 | passed | 4 | 7 | 88,639 | 3,032 | 91,671 | 36.54 | True |
| [C21](C21/batch_case.json) | completed | 9/9 | passed | 4 | 7 | 80,903 | 2,428 | 83,331 | 29.47 | True |
| [C26](C26/batch_case.json) | completed | 9/9 | passed | 5 | 8 | 108,926 | 2,413 | 111,339 | 33.84 | True |
| [C31](C31/batch_case.json) | completed | 9/9 | passed | 3 | 4 | 38,178 | 1,983 | 40,161 | 35.79 | True |
| [C36](C36/batch_case.json) | completed | 9/9 | passed | 3 | 4 | 38,150 | 1,140 | 39,290 | 17.91 | True |
| [C41](C41/batch_case.json) | completed | 9/9 | passed | 3 | 4 | 37,161 | 875 | 38,036 | 15.43 | True |
| [C46](C46/batch_case.json) | completed | 9/9 | passed | 3 | 5 | 50,845 | 1,800 | 52,645 | 23.24 | True |
| [C51](C51/batch_case.json) | completed | 9/9 | passed | 2 | 4 | 35,255 | 950 | 36,205 | 14.0 | True |

Recorded totals: tool_calls=39; model_calls=61; input_tokens=661,355; output_tokens=20,680; total_tokens=682,035; seconds=303.06.
Batch wall time (including startup and scoring): 488.89 seconds.

Full acceptance requires exit code zero, original completed, existing gold acceptance and separate report acceptance. Missing answers have gold N/A, not zero accuracy. Missing stats are not treated as known zero usage. Totals include only recorded stats; failed/in-flight requests may have unknown additional usage. Structured gold and targeted report checks are not unrestricted semantic grading or a stability estimate.
