# Multi Agent serial batch

Split: test.

Method: multi_agent.

Finished: 17/17. Original completed: 6. Full acceptance: 3.

One process per case, in the requested order. No batch repair or retry. Each solver uses its own revision limit.

| Case | Original status | Gold | Report | Tools | Model calls | Input tokens | Output tokens | Total tokens | Seconds | Full pass |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [C03](C03/batch_case.json) | completed | 8/9 | passed | 3 | 5 | 48,300 | 2,016 | 50,316 | 15.85 | False |
| [C05](C05/batch_case.json) | completed | 4/9 | passed | 2 | 4 | 26,708 | 1,530 | 28,238 | 12.57 | False |
| [C09](C09/batch_case.json) | failed_checks | 2/9 | failed | 3 | 7 | 62,707 | 3,597 | 66,304 | 26.25 | False |
| [C12](C12/batch_case.json) | completed | 9/9 | passed | 3 | 7 | 57,100 | 3,068 | 60,168 | 24.35 | True |
| [C15](C15/batch_case.json) | failed_checks | 7/9 | passed | 3 | 7 | 48,861 | 2,841 | 51,702 | 22.72 | False |
| [C19](C19/batch_case.json) | failed_checks | 6/9 | passed | 4 | 8 | 64,224 | 3,243 | 67,467 | 28.8 | False |
| [C22](C22/batch_case.json) | failed_checks | N/A | failed | 3 | 7 | 51,068 | 4,212 | 55,280 | 31.87 | False |
| [C25](C25/batch_case.json) | completed | 8/9 | passed | 3 | 7 | 53,248 | 2,673 | 55,921 | 20.5 | False |
| [C29](C29/batch_case.json) | failed_checks | 7/9 | failed | 5 | 9 | 85,304 | 3,122 | 88,426 | 27.5 | False |
| [C33](C33/batch_case.json) | failed_checks | 1/9 | passed | 2 | 6 | 37,932 | 1,839 | 39,771 | 17.61 | False |
| [C35](C35/batch_case.json) | failed_checks | N/A | failed | 1 | 5 | 28,208 | 2,931 | 31,139 | 22.52 | False |
| [C39](C39/batch_case.json) | failed_checks | 8/9 | failed | 3 | 7 | 55,317 | 1,819 | 57,136 | 19.97 | False |
| [C42](C42/batch_case.json) | completed | 9/9 | passed | 3 | 5 | 41,112 | 1,058 | 42,170 | 13.22 | True |
| [C45](C45/batch_case.json) | completed | 9/9 | passed | 3 | 5 | 41,038 | 1,164 | 42,202 | 12.84 | True |
| [C49](C49/batch_case.json) | failed_checks | 2/9 | failed | 4 | 8 | 73,461 | 2,822 | 76,283 | 24.42 | False |
| [C52](C52/batch_case.json) | failed_checks | 7/9 | failed | 3 | 7 | 53,389 | 3,175 | 56,564 | 24.93 | False |
| [C55](C55/batch_case.json) | failed_checks | N/A | failed | 2 | 6 | 47,603 | 3,338 | 50,941 | 23.81 | False |

Recorded totals: tool_calls=50; model_calls=110; input_tokens=875,580; output_tokens=44,448; total_tokens=920,028; seconds=369.73.
Batch wall time (including startup and scoring): 601.67 seconds.

Full acceptance requires exit code zero, original completed, existing gold acceptance and separate report acceptance. Missing answers have gold N/A, not zero accuracy. Missing stats are not treated as known zero usage. Totals include only recorded stats; failed/in-flight requests may have unknown additional usage. Structured gold and targeted report checks are not unrestricted semantic grading or a stability estimate.
