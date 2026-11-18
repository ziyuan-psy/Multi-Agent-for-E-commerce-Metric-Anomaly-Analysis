# Single-agent serial batch

Finished: 4/4. Original completed: 4. Full acceptance: 4.

One process per case, in the requested order. No batch repair or retry; existing Agent settings and same-session revisions are unchanged.

| Case | Original status | Gold | Report | Tools | Model calls | Input tokens | Output tokens | Total tokens | Seconds | Full pass |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [C06](C06/batch_case.json) | completed | 9/9 | passed | 3 | 5 | 51,002 | 1,611 | 52,613 | 17.0 | True |
| [C07](C07/batch_case.json) | completed | 9/9 | passed | 4 | 7 | 73,726 | 2,615 | 76,341 | 20.72 | True |
| [C11](C11/batch_case.json) | completed | 9/9 | passed | 3 | 5 | 50,844 | 1,961 | 52,805 | 15.35 | True |
| [C18](C18/batch_case.json) | completed | 9/9 | passed | 4 | 6 | 67,612 | 2,331 | 69,943 | 19.76 | True |

Recorded totals: tool_calls=14; model_calls=23; input_tokens=243,184; output_tokens=8,518; total_tokens=251,702; seconds=72.83.
Batch wall time (including startup and scoring): 136.59 seconds.

Full acceptance requires exit code zero, original completed, existing gold acceptance and separate report acceptance. Missing answers have gold N/A, not zero accuracy. Missing stats are not treated as known zero usage. Totals include only recorded stats; failed/in-flight requests may have unknown additional usage. Structured gold and targeted report checks are not unrestricted semantic grading or a stability estimate.
