# Two-agent investigation

Status: completed

China's conversion rate dropped this week. Did Google search (Adwords) conversion get worse?

## Explanation

YouTube's own conversion rate remained near its eight-week baseline. YouTube increased its share of sessions compared with its eight-week baseline.

No queried session source showed an own-conversion-rate decline beyond the anomaly threshold.

The observed data support this pattern; the underlying operational trigger is not established.

## Checked context and contribution

Documented event matching China: China Double-11 pre-sale (2026-10-26 to 2026-11-01; comparison_period, baseline). A scope/time match alone does not establish causation.

Channel decomposition versus the eight-week reference: own-rate effect +0.0290 pp; traffic-mix effect -3.9345 pp (Q3). YouTube has the largest same-direction combined effect: -3.4386 pp; its session traffic weight (source sessions / all sessions) is 32.62% versus 11.96% at baseline. Its converted-session share (source purchase sessions / all purchase sessions) is 15.85%; this numerator share is distinct from the session denominator weight used for mix effects. Its own conversion is 12.07% versus 11.99%. The difference from the headline change is +0.0001 pp because the headline averages weekly overall rates while decomposition uses average denominator weights and member weekly rates. These effects describe the observed data and do not establish an operational trigger.

## KPI comparison

![Checked overall KPI comparison](chart.svg)

## Verified numeric facts

Rates with unit % are displayed as percentages.

| Scope | Measure | Unit | Current | Comparison | Eight-week mean | Evidence |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Overall question population | conversion_rate | % | 24.85 | 28.78 | 28.76 | Q2 |
| Overall question population | sessions | sessions | 3,758 | 3,148 | 2,918.62 | Q2 |
| Overall question population | purchase_sessions | sessions | 934 | 906 | 839.38 | Q2 |
| Session source Adwords | sessions | sessions | 1,823 | 1,993 | 1,846.62 | Q3 |
| Session source Adwords | purchase_sessions | sessions | 547 | 598 | 554 | Q3 |
| Session source Adwords | conversion_rate | % | 30.01 | 30.01 | 30.00 | Q3 |
| Session source Adwords | traffic_weight | % | 48.51 | 63.31 | 63.27 | Q3 |
| Session source Adwords | purchase_session_share | % | 58.57 | 66.00 | 66.00 | Q3 |
| Session source Adwords | rate_effect | pp | 0.00 | N/A | N/A | Q3 |
| Session source Adwords | mix_effect | pp | -0.18 | N/A | N/A | Q3 |
| Session source Email | sessions | sessions | 145 | 160 | 146.88 | Q3 |
| Session source Email | purchase_sessions | sessions | 58 | 64 | 58.75 | Q3 |
| Session source Email | conversion_rate | % | 40.00 | 40.00 | 40.00 | Q3 |
| Session source Email | traffic_weight | % | 3.86 | 5.08 | 5.03 | Q3 |
| Session source Email | purchase_session_share | % | 6.21 | 7.06 | 7.00 | Q3 |
| Session source Email | rate_effect | pp | 0.00 | N/A | N/A | Q3 |
| Session source Email | mix_effect | pp | -0.13 | N/A | N/A | Q3 |
| Session source Facebook | sessions | sessions | 164 | 180 | 168 | Q3 |
| Session source Facebook | purchase_sessions | sessions | 41 | 45 | 42 | Q3 |
| Session source Facebook | conversion_rate | % | 25.00 | 25.00 | 25.00 | Q3 |
| Session source Facebook | traffic_weight | % | 4.36 | 5.72 | 5.76 | Q3 |
| Session source Facebook | purchase_session_share | % | 4.39 | 4.97 | 5.00 | Q3 |
| Session source Facebook | rate_effect | pp | 0.00 | N/A | N/A | Q3 |
| Session source Facebook | mix_effect | pp | 0.05 | N/A | N/A | Q3 |
| Session source Organic | sessions | sessions | 400 | 440 | 408 | Q3 |
| Session source Organic | purchase_sessions | sessions | 140 | 154 | 142.75 | Q3 |
| Session source Organic | conversion_rate | % | 35.00 | 35.00 | 34.99 | Q3 |
| Session source Organic | traffic_weight | % | 10.64 | 13.98 | 13.98 | Q3 |
| Session source Organic | purchase_session_share | % | 14.99 | 17.00 | 17.01 | Q3 |
| Session source Organic | rate_effect | pp | 0.00 | N/A | N/A | Q3 |
| Session source Organic | mix_effect | pp | -0.21 | N/A | N/A | Q3 |
| Session source YouTube | sessions | sessions | 1,226 | 375 | 349.12 | Q3 |
| Session source YouTube | purchase_sessions | sessions | 148 | 45 | 41.88 | Q3 |
| Session source YouTube | conversion_rate | % | 12.07 | 12.00 | 11.99 | Q3 |
| Session source YouTube | traffic_weight | % | 32.62 | 11.91 | 11.96 | Q3 |
| Session source YouTube | purchase_session_share | % | 15.85 | 4.97 | 4.99 | Q3 |
| Session source YouTube | rate_effect | pp | 0.03 | N/A | N/A | Q3 |
| Session source YouTube | mix_effect | pp | -3.46 | N/A | N/A | Q3 |
