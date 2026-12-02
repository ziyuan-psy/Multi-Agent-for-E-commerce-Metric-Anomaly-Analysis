# Single Agent serial batch

Split: test.

Method: single_agent.

Finished: 17/17. Original completed: 10. Full acceptance: 3.

One process per case, in the requested order. No batch repair or retry. Each solver uses its own revision limit.

| Case | Original status | Gold | Report | Tools | Model calls | Input tokens | Output tokens | Total tokens | Seconds | Full pass |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [C03](C03/batch_case.json) | completed | 8/9 | passed | 5 | 6 | 79,051 | 1,958 | 81,009 | 23.18 | False |
| [C05](C05/batch_case.json) | completed | 4/9 | passed | 3 | 5 | 47,042 | 1,445 | 48,487 | 16.15 | False |
| [C09](C09/batch_case.json) | completed | 6/9 | passed | 3 | 5 | 53,149 | 2,169 | 55,318 | 16.19 | False |
| [C12](C12/batch_case.json) | failed_checks | 8/9 | failed | 4 | 7 | 78,911 | 3,761 | 82,672 | 30.93 | False |
| [C15](C15/batch_case.json) | failed_checks | 7/9 | passed | 3 | 6 | 57,879 | 2,554 | 60,433 | 20.2 | False |
| [C19](C19/batch_case.json) | failed_checks | 6/9 | passed | 3 | 6 | 56,358 | 1,706 | 58,064 | 16.24 | False |
| [C22](C22/batch_case.json) | failed_checks | N/A | failed | 2 | 5 | 47,662 | 2,644 | 50,306 | 18.2 | False |
| [C25](C25/batch_case.json) | failed_checks | 5/9 | passed | 3 | 6 | 68,192 | 2,864 | 71,056 | 20.02 | False |
| [C29](C29/batch_case.json) | completed | 6/9 | passed | 4 | 7 | 85,942 | 2,635 | 88,577 | 21.77 | False |
| [C33](C33/batch_case.json) | completed | 1/9 | passed | 2 | 3 | 24,866 | 656 | 25,522 | 6.43 | False |
| [C35](C35/batch_case.json) | failed_checks | N/A | failed | 2 | 5 | 53,371 | 2,376 | 55,747 | 18.5 | False |
| [C39](C39/batch_case.json) | completed | 9/9 | passed | 4 | 5 | 48,128 | 1,874 | 50,002 | 16.06 | True |
| [C42](C42/batch_case.json) | completed | 9/9 | passed | 3 | 4 | 37,222 | 1,014 | 38,236 | 12.19 | True |
| [C45](C45/batch_case.json) | completed | 9/9 | passed | 3 | 4 | 37,136 | 1,266 | 38,402 | 10.48 | True |
| [C49](C49/batch_case.json) | completed | 1/9 | passed | 4 | 6 | 63,606 | 2,068 | 65,674 | 16.14 | False |
| [C52](C52/batch_case.json) | completed | 7/9 | passed | 2 | 4 | 36,681 | 1,660 | 38,341 | 18.25 | False |
| [C55](C55/batch_case.json) | failed_checks | N/A | failed | 2 | 5 | 53,282 | 2,810 | 56,092 | 19.16 | False |

Recorded totals: tool_calls=52; model_calls=89; input_tokens=928,478; output_tokens=35,460; total_tokens=963,938; seconds=300.09.
Batch wall time (including startup and scoring): 533.76 seconds.

Full acceptance requires exit code zero, original completed, existing gold acceptance and separate report acceptance. Missing answers have gold N/A, not zero accuracy. Missing stats are not treated as known zero usage. Totals include only recorded stats; failed/in-flight requests may have unknown additional usage. Structured gold and targeted report checks are not unrestricted semantic grading or a stability estimate.
