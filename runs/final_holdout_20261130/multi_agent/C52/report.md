# Two-agent investigation

Status: failed_checks

China's revenue dropped sharply versus last week. What went wrong?

## Explanation

Explanation requires revision.





## Checked context and contribution

Documented event matching China: China Double-11 pre-sale (2026-10-26 to 2026-11-01; comparison_period, baseline). A scope/time match alone does not establish causation.

Search has the largest same-direction revenue contribution versus the eight-week mean: 55.04% of the overall change (Q2).

These channel changes describe ordinary variation; no anomaly driver is assigned.

Revenue = orders × units per order × average unit price is verified per week (Q3). Baseline facts average weekly values; factor-change references use ratios of eight-week totals to preserve the multiplicative identity.

## KPI comparison

![Checked overall KPI comparison](chart.svg)

## Verified numeric facts

Revenue uses the dictionary's money unit; a currency is not specified in that dictionary.

| Scope | Measure | Unit | Current | Comparison | Eight-week mean | Evidence |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Overall question population | revenue | money | 61,756.54 | 67,689.89 | 62,682.32 | Q2 |
| Channel Email | revenue | money | 4,327.64 | 4,774.68 | 4,369.90 | Q2 |
| Channel Email | contribution_to_baseline_change | % | 4.56 | N/A | N/A | Q2 |
| Channel Display | revenue | money | 3,052.76 | 3,395.17 | 3,128.76 | Q2 |
| Channel Display | contribution_to_baseline_change | % | 8.21 | N/A | N/A | Q2 |
| Channel Facebook | revenue | money | 3,045.59 | 3,318.80 | 3,139.42 | Q2 |
| Channel Facebook | contribution_to_baseline_change | % | 10.14 | N/A | N/A | Q2 |
| Channel Organic | revenue | money | 10,454.91 | 11,576.83 | 10,659.06 | Q2 |
| Channel Organic | contribution_to_baseline_change | % | 22.05 | N/A | N/A | Q2 |
| Channel Search | revenue | money | 40,875.64 | 44,624.41 | 41,385.19 | Q2 |
| Channel Search | contribution_to_baseline_change | % | 55.04 | N/A | N/A | Q2 |
| Revenue decomposition | orders | count | 728 | 797 | 738.38 | Q3 |
| Revenue decomposition | units | count | 1,045 | 1,158 | 1,071.5 | Q3 |
| Revenue decomposition | units_per_order | decimal | 1.44 | 1.45 | 1.45 | Q3 |
| Revenue decomposition | avg_unit_price | money | 59.10 | 58.45 | 58.50 | Q3 |
| Revenue decomposition | aov | money | 84.83 | 84.93 | 84.89 | Q3 |

Checks / limitations:
- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: conclusion. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.
