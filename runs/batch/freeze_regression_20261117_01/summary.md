# Single-agent serial batch

Finished: 8/8. Original completed: 8. Full acceptance: 8.

One process per case, in the requested order. No batch repair or retry; existing Agent settings and same-session revisions are unchanged.

| Case | Original status | Gold | Report | Tools | Model calls | Input tokens | Output tokens | Total tokens | Seconds | Full pass |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [C01](C01/batch_case.json) | completed | 9/9 | passed | 4 | 6 | 69,987 | 1,894 | 71,881 | 28.58 | True |
| [C06](C06/batch_case.json) | completed | 9/9 | passed | 3 | 6 | 65,296 | 2,113 | 67,409 | 23.57 | True |
| [C07](C07/batch_case.json) | completed | 9/9 | passed | 3 | 5 | 52,810 | 2,185 | 54,995 | 29.21 | True |
| [C11](C11/batch_case.json) | completed | 9/9 | passed | 3 | 5 | 50,395 | 1,668 | 52,063 | 21.59 | True |
| [C18](C18/batch_case.json) | completed | 9/9 | passed | 4 | 6 | 69,866 | 2,859 | 72,725 | 33.6 | True |
| [C21](C21/batch_case.json) | completed | 9/9 | passed | 4 | 6 | 64,115 | 1,727 | 65,842 | 21.25 | True |
| [C41](C41/batch_case.json) | completed | 9/9 | passed | 3 | 4 | 37,161 | 1,004 | 38,165 | 12.9 | True |
| [C46](C46/batch_case.json) | completed | 9/9 | passed | 3 | 5 | 50,443 | 1,991 | 52,434 | 26.52 | True |

Recorded totals: tool_calls=27; model_calls=43; input_tokens=460,073; output_tokens=15,441; total_tokens=475,514; seconds=197.22.
Batch wall time (including startup and scoring): 289.79 seconds.

Full acceptance requires exit code zero, original completed, existing gold acceptance and separate report acceptance. Missing answers have gold N/A, not zero accuracy. Missing stats are not treated as known zero usage. Totals include only recorded stats; failed/in-flight requests may have unknown additional usage. Structured gold and targeted report checks are not unrestricted semantic grading or a stability estimate.
