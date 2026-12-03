| Metric | Fixed SQL | Single agent | Two agents |
| --- | --- | --- | --- |
| Completed | 4/17 (23.5%) | 10/17 (58.8%) | 6/17 (35.3%) |
| Accepted answer coverage | 4/17 (23.5%) | 10/17 (58.8%) | 6/17 (35.3%) |
| Full success | 2/17 (11.8%) | 3/17 (17.6%) | 3/17 (17.6%) |
| Precision (accepted alarms) | 3/3 (100.0%) | 6/7 (85.7%) | 5/5 (100.0%) |
| Recall (answered only) | 3/4 (75.0%) | 6/8 (75.0%) | 5/6 (83.3%) |
| Recall (end to end) | 3/14 (21.4%) | 6/14 (42.9%) | 5/14 (35.7%) |
| Missed or undelivered true anomalies | 11/14 (78.6%) | 8/14 (57.1%) | 9/14 (64.3%) |
| False alarms / all normal controls | 0/3 (0.0%) | 1/3 (33.3%) | 0/3 (0.0%) |
| Normal control answer coverage | 0/3 (0.0%) | 2/3 (66.7%) | 0/3 (0.0%) |
| False alarm rate (answered normal controls) | N/A (0/0) | 1/2 (50.0%) | N/A (0/0) |
| Root cause type, end to end | 3/14 (21.4%) | 5/14 (35.7%) | 5/14 (35.7%) |
| Root cause + driver top-1, end to end | 2/14 (14.3%) | 5/14 (35.7%) | 5/14 (35.7%) |
| All three KPI values correct, end to end | 3/17 (17.6%) | 5/17 (29.4%) | 4/17 (23.5%) |
| Evidence consistency, end to end | 4/17 (23.5%) | 10/17 (58.8%) | 6/17 (35.3%) |
| Explicit hypothesis verdict correct, end to end | 1/5 (20.0%) | 3/5 (60.0%) | 3/5 (60.0%) |
| SQL attempt success | 46/46 (100.0%) | 31/35 (88.6%) | 31/33 (93.9%) |

| Outcome | Fixed SQL | Single agent | Two agents |
| --- | --- | --- | --- |
| TP | 3 | 6 | 5 |
| FP | 0 | 1 | 0 |
| FN | 1 | 2 | 1 |
| TN | 0 | 1 | 0 |
| U+ | 10 | 6 | 8 |
| U- | 3 | 1 | 3 |

| Measure | Fixed SQL | Single agent | Two agents |
| --- | --- | --- | --- |
| Mean recorded tool calls | 3.59 | 3.06 | 2.94 |
| Mean process seconds | 2.5 | 31.2 | 35.2 |
| Recorded model calls | 0 | 89 | 110 |
| Recorded input tokens | 0 | 928,478 | 875,580 |
| Recorded output tokens | 0 | 35,460 | 44,448 |
| Recorded total tokens | 0 | 963,938 | 920,028 |
| Cases with possibly incomplete usage | none | none | none |
