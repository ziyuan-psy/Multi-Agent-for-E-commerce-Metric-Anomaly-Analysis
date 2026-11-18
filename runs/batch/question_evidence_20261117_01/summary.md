# Single-agent serial batch

Finished: 3/3. Original completed: 3. Full acceptance: 3.

One process per case, in the requested order. No batch repair or retry; existing Agent settings and same-session revisions are unchanged.

| Case | Original status | Gold | Report | Tools | Model calls | Input tokens | Output tokens | Total tokens | Seconds | Full pass |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [C06](C06/batch_case.json) | completed | 9/9 | passed | 3 | 5 | 50,647 | 1,629 | 52,276 | 28.78 | True |
| [C21](C21/batch_case.json) | completed | 9/9 | passed | 4 | 6 | 68,667 | 1,839 | 70,506 | 26.52 | True |
| [C46](C46/batch_case.json) | completed | 9/9 | passed | 3 | 5 | 52,769 | 2,021 | 54,790 | 27.67 | True |

Recorded totals: tool_calls=10; model_calls=16; input_tokens=172,083; output_tokens=5,489; total_tokens=177,572; seconds=82.97.
Batch wall time (including startup and scoring): 119.15 seconds.

Full acceptance requires exit code zero, original completed, existing gold acceptance and separate report acceptance. Missing answers have gold N/A, not zero accuracy. Missing stats are not treated as known zero usage. Totals include only recorded stats; failed/in-flight requests may have unknown additional usage. Structured gold and targeted report checks are not unrestricted semantic grading or a stability estimate.
