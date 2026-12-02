# Sql Playbook serial batch

Split: test.

Method: sql_playbook.

Finished: 17/17. Original completed: 4. Full acceptance: 2.

One process per case, in the requested order. No batch repair or retry. Each solver uses its own revision limit.

| Case | Original status | Gold | Report | Tools | Model calls | Input tokens | Output tokens | Total tokens | Seconds | Full pass |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [C03](C03/batch_case.json) | stopped | N/A | failed | 0 | 0 | 0 | 0 | 0 | 0.14 | False |
| [C05](C05/batch_case.json) | stopped | N/A | failed | 0 | 0 | 0 | 0 | 0 | 0.11 | False |
| [C09](C09/batch_case.json) | stopped | N/A | failed | 6 | 0 | 0 | 0 | 0 | 0.68 | False |
| [C12](C12/batch_case.json) | stopped | N/A | failed | 6 | 0 | 0 | 0 | 0 | 0.53 | False |
| [C15](C15/batch_case.json) | stopped | N/A | failed | 3 | 0 | 0 | 0 | 0 | 0.27 | False |
| [C19](C19/batch_case.json) | stopped | N/A | failed | 3 | 0 | 0 | 0 | 0 | 0.25 | False |
| [C22](C22/batch_case.json) | stopped | N/A | failed | 2 | 0 | 0 | 0 | 0 | 0.23 | False |
| [C25](C25/batch_case.json) | stopped | N/A | failed | 6 | 0 | 0 | 0 | 0 | 0.53 | False |
| [C29](C29/batch_case.json) | completed | 7/9 | passed | 6 | 0 | 0 | 0 | 0 | 0.76 | False |
| [C33](C33/batch_case.json) | completed | 1/9 | passed | 3 | 0 | 0 | 0 | 0 | 0.33 | False |
| [C35](C35/batch_case.json) | stopped | N/A | failed | 2 | 0 | 0 | 0 | 0 | 0.19 | False |
| [C39](C39/batch_case.json) | stopped | N/A | failed | 4 | 0 | 0 | 0 | 0 | 0.38 | False |
| [C42](C42/batch_case.json) | completed | 9/9 | passed | 4 | 0 | 0 | 0 | 0 | 0.51 | True |
| [C45](C45/batch_case.json) | completed | 9/9 | passed | 4 | 0 | 0 | 0 | 0 | 0.55 | True |
| [C49](C49/batch_case.json) | stopped | N/A | failed | 4 | 0 | 0 | 0 | 0 | 0.3 | False |
| [C52](C52/batch_case.json) | stopped | N/A | failed | 6 | 0 | 0 | 0 | 0 | 0.57 | False |
| [C55](C55/batch_case.json) | stopped | N/A | failed | 2 | 0 | 0 | 0 | 0 | 0.22 | False |

Recorded totals: tool_calls=61; model_calls=0; input_tokens=0; output_tokens=0; total_tokens=0; seconds=6.55.
Batch wall time (including startup and scoring): 44.51 seconds.

Full acceptance requires exit code zero, original completed, existing gold acceptance and separate report acceptance. Missing answers have gold N/A, not zero accuracy. Missing stats are not treated as known zero usage. Totals include only recorded stats; failed/in-flight requests may have unknown additional usage. Structured gold and targeted report checks are not unrestricted semantic grading or a stability estimate.
