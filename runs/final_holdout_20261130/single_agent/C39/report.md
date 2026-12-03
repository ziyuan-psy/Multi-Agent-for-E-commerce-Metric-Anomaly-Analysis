# Single-agent investigation

Status: completed

Is the cancellation rate abnormal this week? If so, where is it coming from?

## Explanation

Japan's own order cancellation rate was above its eight-week baseline.



The observed data support this pattern; the underlying operational trigger is not established.

## Checked context and contribution

Cancellation rate uses Cancelled orders / all orders, bucketed by order creation week. Baselines average eight complete prior weekly rates; country cancelled/all-order counts are checked against the original overall population.

No documented calendar event matches the overall all countries scope and analysis periods; no calendar attribution is made.

## Verified numeric facts

Rates with unit % are displayed as percentages.

| Scope | Measure | Unit | Current | Comparison | Eight-week mean | Evidence |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Overall question population | cancel_rate | % | 13.19 | 11.98 | 11.99 | Q2 |
| Overall question population | cancelled_orders | count | 324 | 306 | 295.62 | Q2 |
| Overall question population | all_orders | count | 2,456 | 2,554 | 2,465.5 | Q2 |
| Country Australia | cancel_rate | % | 13.21 | 11.11 | 11.74 | Q4 |
| Country Australia | cancelled_orders | count | 7 | 6 | 6.25 | Q4 |
| Country Australia | all_orders | count | 53 | 54 | 53.25 | Q4 |
| Country Belgium | cancel_rate | % | 10.71 | 14.29 | 11.61 | Q4 |
| Country Belgium | cancelled_orders | count | 3 | 4 | 3.25 | Q4 |
| Country Belgium | all_orders | count | 28 | 28 | 28 | Q4 |
| Country Brasil | cancel_rate | % | 11.88 | 12.02 | 11.95 | Q4 |
| Country Brasil | cancelled_orders | count | 43 | 44 | 43.12 | Q4 |
| Country Brasil | all_orders | count | 362 | 366 | 360.88 | Q4 |
| Country China | cancel_rate | % | 12.08 | 12.03 | 12.03 | Q4 |
| Country China | cancelled_orders | count | 100 | 109 | 101 | Q4 |
| Country China | all_orders | count | 828 | 906 | 839.38 | Q4 |
| Country France | cancel_rate | % | 12.71 | 10.92 | 12.10 | Q4 |
| Country France | cancelled_orders | count | 15 | 13 | 14.25 | Q4 |
| Country France | all_orders | count | 118 | 119 | 117.75 | Q4 |
| Country Germany | cancel_rate | % | 11.65 | 12.50 | 11.97 | Q4 |
| Country Germany | cancelled_orders | count | 12 | 13 | 12.25 | Q4 |
| Country Germany | all_orders | count | 103 | 104 | 102.38 | Q4 |
| Country Japan | cancel_rate | % | 60.00 | 11.67 | 12.37 | Q4 |
| Country Japan | cancelled_orders | count | 36 | 7 | 7.38 | Q4 |
| Country Japan | all_orders | count | 60 | 60 | 59.62 | Q4 |
| Country Poland | cancel_rate | % | 12.50 | 12.50 | 9.38 | Q4 |
| Country Poland | cancelled_orders | count | 1 | 1 | 0.75 | Q4 |
| Country Poland | all_orders | count | 8 | 8 | 8 | Q4 |
| Country South Korea | cancel_rate | % | 12.21 | 12.03 | 12.02 | Q4 |
| Country South Korea | cancelled_orders | count | 16 | 16 | 15.62 | Q4 |
| Country South Korea | all_orders | count | 131 | 133 | 130 | Q4 |
| Country Spain | cancel_rate | % | 11.11 | 12.00 | 11.98 | Q4 |
| Country Spain | cancelled_orders | count | 11 | 12 | 11.88 | Q4 |
| Country Spain | all_orders | count | 99 | 100 | 99.12 | Q4 |
| Country United Kingdom | cancel_rate | % | 13.27 | 11.61 | 12.07 | Q4 |
| Country United Kingdom | cancelled_orders | count | 15 | 13 | 13.38 | Q4 |
| Country United Kingdom | all_orders | count | 113 | 112 | 110.88 | Q4 |
| Country United States | cancel_rate | % | 11.75 | 12.06 | 11.95 | Q4 |
| Country United States | cancelled_orders | count | 65 | 68 | 66.5 | Q4 |
| Country United States | all_orders | count | 553 | 564 | 556.25 | Q4 |
