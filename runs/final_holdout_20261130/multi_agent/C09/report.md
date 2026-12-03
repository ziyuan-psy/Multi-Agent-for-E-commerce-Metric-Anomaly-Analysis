# Two-agent investigation

Status: failed_checks

Total revenue grew strongly this week. Is China the reason?

## Explanation

Explanation requires revision.





## Checked context and contribution

Documented event matching China: China Double-11 pre-sale (2026-10-26 to 2026-11-01; comparison_period, baseline). A scope/time match alone does not establish causation.

Display has the largest same-direction revenue contribution versus the eight-week mean: 116.41% of the overall change (Q2).

## KPI comparison

![Checked overall KPI comparison](chart.svg)

## Verified numeric facts

Revenue uses the dictionary's money unit; a currency is not specified in that dictionary.

| Scope | Measure | Unit | Current | Comparison | Eight-week mean | Evidence |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Overall question population | revenue | money | 67,862.06 | 67,689.89 | 62,682.32 | Q2 |
| Channel Display | revenue | money | 9,158.28 | 3,395.17 | 3,128.76 | Q2 |
| Channel Display | contribution_to_baseline_change | % | 116.41 | N/A | N/A | Q2 |
| Channel Email | revenue | money | 4,327.64 | 4,774.68 | 4,369.90 | Q2 |
| Channel Email | contribution_to_baseline_change | % | -0.82 | N/A | N/A | Q2 |
| Channel Facebook | revenue | money | 3,045.59 | 3,318.80 | 3,139.42 | Q2 |
| Channel Facebook | contribution_to_baseline_change | % | -1.81 | N/A | N/A | Q2 |
| Channel Organic | revenue | money | 10,454.91 | 11,576.83 | 10,659.06 | Q2 |
| Channel Organic | contribution_to_baseline_change | % | -3.94 | N/A | N/A | Q2 |
| Channel Search | revenue | money | 40,875.64 | 44,624.41 | 41,385.19 | Q2 |
| Channel Search | contribution_to_baseline_change | % | -9.84 | N/A | N/A | Q2 |
| Channel Search (Adwords) | sessions | sessions | 1,823 | 1,993 | 1,846.62 | Q3 |
| Channel Search (Adwords) | purchase_sessions | sessions | 547 | 598 | 554 | Q3 |
| Channel Search (Adwords) | conversion_rate | % | 30.01 | 30.01 | 30.00 | Q3 |
| Channel Email (Email) | sessions | sessions | 145 | 160 | 146.88 | Q3 |
| Channel Email (Email) | purchase_sessions | sessions | 58 | 64 | 58.75 | Q3 |
| Channel Email (Email) | conversion_rate | % | 40.00 | 40.00 | 40.00 | Q3 |
| Channel Facebook (Facebook) | sessions | sessions | 164 | 180 | 168 | Q3 |
| Channel Facebook (Facebook) | purchase_sessions | sessions | 41 | 45 | 42 | Q3 |
| Channel Facebook (Facebook) | conversion_rate | % | 25.00 | 25.00 | 25.00 | Q3 |
| Channel Organic (Organic) | sessions | sessions | 400 | 440 | 408 | Q3 |
| Channel Organic (Organic) | purchase_sessions | sessions | 140 | 154 | 142.75 | Q3 |
| Channel Organic (Organic) | conversion_rate | % | 35.00 | 35.00 | 34.99 | Q3 |
| Channel Display (YouTube) | sessions | sessions | 1,050 | 375 | 349.12 | Q3 |
| Channel Display (YouTube) | purchase_sessions | sessions | 126 | 45 | 41.88 | Q3 |
| Channel Display (YouTube) | conversion_rate | % | 12.00 | 12.00 | 11.99 | Q3 |

Checks / limitations:
- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: conclusion, hypothesis explanation. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.
- An anomalous metric cannot use a no_anomaly label. Select a mechanism supported by the observed session/conversion changes.
