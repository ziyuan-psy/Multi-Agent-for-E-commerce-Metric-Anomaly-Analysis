# Gold cases summary (test)

| case | question | anomaly | metric | scope | WoW | vs 8-week mean | root_cause_type | main_driver | hypothesis |
|---|---|:---:|---|---|---:|---:|---|---|---|
| C03 | Why did the women's department return rate go up this week? | True | return_rate | Women department | +19.4% | +15.1% | category_return_spike | category = Swim | — |
| C05 | Returns went up this week. Is Brazil behind the higher return rate? | True | return_rate | Site-wide | +16.9% | +11.4% | category_return_spike | category = Outerwear & Coats | Brazil is driving the return-rate increase → rejected |
| C09 | Total revenue grew strongly this week. Is China the reason? | True | revenue | Site-wide | +6.2% | +10.1% | channel_traffic_spike | traffic_source = Display | China is driving the revenue increase → rejected |
| C12 | Brazil's revenue fell this week. Is it because conversion got worse? | True | revenue | Brazil | -14.0% | -13.0% | channel_traffic_drop | traffic_source = Facebook | Worse conversion caused the decline → rejected |
| C15 | Why did the UK's order count fall this week? | True | orders | United Kingdom | -19.2% | -17.9% | channel_traffic_drop | traffic_source = Search | — |
| C19 | Why did Brazil's order count fall this week? | True | orders | Brazil | -12.4% | -11.3% | funnel_conversion_drop | browser = Safari | — |
| C22 | Why did the average order value in the US drop this week? | True | aov | United States | -18.7% | -18.6% | aov_drop_basket_size | revenue_decomposition = units_per_order | — |
| C25 | What explains the decline in Brazil's revenue this week? | True | revenue | Brazil | -15.2% | -14.3% | aov_drop_basket_size | revenue_decomposition = units_per_order | — |
| C29 | Why did US revenue fall this week? | True | revenue | United States | -9.9% | -8.7% | price_drop | category = Outerwear & Coats | — |
| C33 | Why are US orders taking longer to ship this week? | True | avg_ship_days | United States | +17.1% | +17.1% | fulfillment_delay_dc | distribution_center = Chicago IL | — |
| C35 | Why did China's average delivery time increase this week? | True | avg_delivery_days | China | +9.9% | +9.9% | fulfillment_delay_dc | distribution_center = Mobile AL | — |
| C39 | Is the cancellation rate abnormal this week? If so, where is it coming from? | True | cancel_rate | Site-wide | +10.1% | +10.0% | country_cancel_spike | country = Japan | — |
| C42 | Why did the US conversion rate fall this week? | True | conversion_rate | United States | -15.4% | -15.4% | mix_shift | session_source = YouTube | — |
| C45 | China's conversion rate dropped this week. Did Google search (Adwords) conversion get worse? | True | conversion_rate | China | -13.6% | -13.6% | mix_shift | session_source = YouTube | Adwords conversion got worse → rejected |
| C49 | Belgium's return rate jumped this week. Is the site-wide return rate abnormal? | False | return_rate | Site-wide | +7.9% | +2.9% | no_anomaly | — | — |
| C52 | China's revenue dropped sharply versus last week. What went wrong? | False | revenue | China | -8.8% | -1.5% | no_anomaly_calendar_effect | — | — |
| C55 | Units sold in China fell versus last week. Is Chinese demand slumping? | False | units | China | -9.8% | -2.5% | no_anomaly_calendar_effect | — | Chinese demand is slumping → rejected |
