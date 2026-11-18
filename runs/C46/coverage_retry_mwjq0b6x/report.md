# Single-agent investigation

Status: failed_checks

Why did US revenue decline compared with last week? Is something wrong with the Facebook channel?

## Explanation

The US revenue decline is not due to Facebook alone. Channel attribution shows the largest drag came from the Search channel, with Facebook contributing a smaller, additional pull. The overall week-over-week drop appears driven by a shift in channel mix rather than a single channel fault, though calendar effects and variability in smaller channels may influence the precise shares.

Channel-level deltas show Facebook declined, but the dominant negative delta comes from Search, which explains the majority of the overall revenue change. Therefore attributing the decline primarily to Facebook is not supported by the attribution results.

Channel attribution relies on weekly deltas and the eight-week baseline. While Search is the primary negative driver, multiple channels contribute to the total change, and calendar effects or sampling variance in smaller channels can affect attribution shares.

## Verified numeric facts

Revenue uses the dictionary's money unit; a currency is not specified in that dictionary.

| Scope | Measure | Unit | Current | Comparison | Eight-week mean | Evidence |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Overall question population | revenue | money | 41,206.31 | 42,195.44 | 41,619.69 | Q3 |
| Channel Display | revenue | money | 2,122.95 | 2,129.19 | 2,102.07 | Q3 |
| Channel Display | contribution_to_baseline_change | % | -5.05 | N/A | N/A | Q3 |
| Channel Email | revenue | money | 3,724.03 | 3,717.64 | 3,733.42 | Q3 |
| Channel Email | contribution_to_baseline_change | % | 2.27 | N/A | N/A | Q3 |
| Channel Facebook | revenue | money | 4,492.61 | 4,627.74 | 4,566.49 | Q3 |
| Channel Facebook | contribution_to_baseline_change | % | 17.87 | N/A | N/A | Q3 |
| Channel Organic | revenue | money | 6,088.24 | 6,354.78 | 6,218.23 | Q3 |
| Channel Organic | contribution_to_baseline_change | % | 31.45 | N/A | N/A | Q3 |
| Channel Search | revenue | money | 24,778.48 | 25,366.09 | 24,999.48 | Q3 |
| Channel Search | contribution_to_baseline_change | % | 53.46 | N/A | N/A | Q3 |
| Channel Search (Adwords) | sessions | sessions | 1,092 | 1,130 | 1,113.5 | Q6 |
| Channel Search (Adwords) | purchase_sessions | sessions | 328 | 339 | 334 | Q6 |
| Channel Search (Adwords) | conversion_rate | % | 30.04 | 30.00 | 30.00 | Q6 |
| Channel Email (Email) | sessions | sessions | 122 | 127 | 125.25 | Q6 |
| Channel Email (Email) | purchase_sessions | sessions | 49 | 51 | 50.12 | Q6 |
| Channel Email (Email) | conversion_rate | % | 40.16 | 40.16 | 40.02 | Q6 |
| Channel Facebook (Facebook) | sessions | sessions | 241 | 248 | 244 | Q6 |
| Channel Facebook (Facebook) | purchase_sessions | sessions | 60 | 62 | 61 | Q6 |
| Channel Facebook (Facebook) | conversion_rate | % | 24.90 | 25.00 | 25.00 | Q6 |
| Channel Organic (Organic) | sessions | sessions | 229 | 240 | 238.12 | Q6 |
| Channel Organic (Organic) | purchase_sessions | sessions | 80 | 84 | 83.38 | Q6 |
| Channel Organic (Organic) | conversion_rate | % | 34.93 | 35.00 | 35.01 | Q6 |
| Channel Display (YouTube) | sessions | sessions | 230 | 233 | 231 | Q6 |
| Channel Display (YouTube) | purchase_sessions | sessions | 28 | 28 | 27.75 | Q6 |
| Channel Display (YouTube) | conversion_rate | % | 12.17 | 12.02 | 12.01 | Q6 |

Checks / limitations:
- mix_shift in this task concerns ratio denominator weights; investigate the mechanism of the additive metric instead.
