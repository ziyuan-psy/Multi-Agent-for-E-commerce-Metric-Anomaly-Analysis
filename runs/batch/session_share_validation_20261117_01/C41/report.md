# Single-agent investigation

Status: failed_checks

Why did the site-wide conversion rate drop this week? Did one channel's conversion get worse?

## Explanation

Explanation requires revision.





## Checked context and contribution

No documented calendar event matches the overall all countries scope and analysis periods; no calendar attribution is made.

Channel decomposition versus the eight-week reference: own-rate effect +0.0056 pp; traffic-mix effect -4.4969 pp (Q3). YouTube has the largest same-direction combined effect: -3.9321 pp; its session traffic weight (source sessions / all sessions) is 36.53% versus 12.45% at baseline. Its converted-session share (source purchase sessions / all purchase sessions) is 18.39%; this numerator share is distinct from the session denominator weight used for mix effects. Its own conversion is 12.01% versus 12.00%. The difference from the headline change is +0.0001 pp because the headline averages weekly overall rates while decomposition uses average denominator weights and member weekly rates. These effects describe the observed data and do not establish an operational trigger.

## Verified numeric facts

Rates with unit % are displayed as percentages.

| Scope | Measure | Unit | Current | Comparison | Eight-week mean | Evidence |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Overall question population | conversion_rate | % | 23.85 | 28.37 | 28.34 | Q2 |
| Overall question population | sessions | sessions | 11,946 | 9,002 | 8,699.62 | Q2 |
| Overall question population | purchase_sessions | sessions | 2,849 | 2,554 | 2,465.5 | Q2 |
| Session source Adwords | sessions | sessions | 4,949 | 5,159 | 4,971.75 | Q3 |
| Session source Adwords | purchase_sessions | sessions | 1,485 | 1,548 | 1,491.5 | Q3 |
| Session source Adwords | conversion_rate | % | 30.01 | 30.01 | 30.00 | Q3 |
| Session source Adwords | traffic_weight | % | 41.43 | 57.31 | 57.15 | Q3 |
| Session source Adwords | purchase_session_share | % | 52.12 | 60.61 | 60.49 | Q3 |
| Session source Adwords | rate_effect | pp | 0.00 | N/A | N/A | Q3 |
| Session source Adwords | mix_effect | pp | -0.26 | N/A | N/A | Q3 |
| Session source Email | sessions | sessions | 492 | 516 | 497 | Q3 |
| Session source Email | purchase_sessions | sessions | 196 | 206 | 198 | Q3 |
| Session source Email | conversion_rate | % | 39.84 | 39.92 | 39.84 | Q3 |
| Session source Email | traffic_weight | % | 4.12 | 5.73 | 5.71 | Q3 |
| Session source Email | purchase_session_share | % | 6.88 | 8.07 | 8.03 | Q3 |
| Session source Email | rate_effect | pp | -0.00 | N/A | N/A | Q3 |
| Session source Email | mix_effect | pp | -0.18 | N/A | N/A | Q3 |
| Session source Facebook | sessions | sessions | 1,052 | 1,076 | 1,054.5 | Q3 |
| Session source Facebook | purchase_sessions | sessions | 263 | 269 | 263.62 | Q3 |
| Session source Facebook | conversion_rate | % | 25.00 | 25.00 | 25.00 | Q3 |
| Session source Facebook | traffic_weight | % | 8.81 | 11.95 | 12.12 | Q3 |
| Session source Facebook | purchase_session_share | % | 9.23 | 10.53 | 10.69 | Q3 |
| Session source Facebook | rate_effect | pp | 0.00 | N/A | N/A | Q3 |
| Session source Facebook | mix_effect | pp | 0.11 | N/A | N/A | Q3 |
| Session source Organic | sessions | sessions | 1,089 | 1,135 | 1,093.12 | Q3 |
| Session source Organic | purchase_sessions | sessions | 381 | 397 | 382.38 | Q3 |
| Session source Organic | conversion_rate | % | 34.99 | 34.98 | 34.98 | Q3 |
| Session source Organic | traffic_weight | % | 9.12 | 12.61 | 12.57 | Q3 |
| Session source Organic | purchase_session_share | % | 13.37 | 15.54 | 15.51 | Q3 |
| Session source Organic | rate_effect | pp | 0.00 | N/A | N/A | Q3 |
| Session source Organic | mix_effect | pp | -0.23 | N/A | N/A | Q3 |
| Session source YouTube | sessions | sessions | 4,364 | 1,116 | 1,083.25 | Q3 |
| Session source YouTube | purchase_sessions | sessions | 524 | 134 | 130 | Q3 |
| Session source YouTube | conversion_rate | % | 12.01 | 12.01 | 12.00 | Q3 |
| Session source YouTube | traffic_weight | % | 36.53 | 12.40 | 12.45 | Q3 |
| Session source YouTube | purchase_session_share | % | 18.39 | 5.25 | 5.27 | Q3 |
| Session source YouTube | rate_effect | pp | 0.00 | N/A | N/A | Q3 |
| Session source YouTube | mix_effect | pp | -3.93 | N/A | N/A | Q3 |

Checks / limitations:
- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: conclusion, hypothesis explanation. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.
