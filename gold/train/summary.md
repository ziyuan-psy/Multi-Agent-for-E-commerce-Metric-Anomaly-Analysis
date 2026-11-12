# Gold cases summary (train)

| case | question | anomaly | metric | scope | WoW | vs 8-week mean | root_cause_type | main_driver | hypothesis |
|---|---|:---:|---|---|---:|---:|---|---|---|
| C01 | Why did the return rate rise noticeably this week compared with last week? | True | return_rate | Site-wide | +38.9% | +32.4% | category_return_spike | category = Jeans | — |
| C02 | What is driving the jump in our overall return rate this week? | True | return_rate | Site-wide | +21.8% | +16.1% | category_return_spike | category = Intimates | — |
| C04 | The US return rate looks high this week. What is causing it? | True | return_rate | United States | +42.7% | +28.6% | category_return_spike | category = Sweaters | — |
| C06 | Why did Brazil's revenue rise compared with last week? Was it caused by a drop in the Google channel? | True | revenue | Brazil | +17.4% | +18.8% | channel_traffic_spike | traffic_source = Facebook | A drop in the Google (Search) channel caused it → rejected |
| C07 | US revenue is up this week. Did Google search traffic grow? | True | revenue | United States | +9.2% | +10.7% | channel_traffic_spike | traffic_source = Email | Growth in the Google (Search) channel drove the increase → rejected |
| C08 | China's orders look flat versus last week. Are they actually abnormal this week, and if so why? | True | orders | China | +0.4% | +8.3% | channel_traffic_spike | traffic_source = Organic | — |
| C10 | Why did South Korea's revenue jump this week? | True | revenue | South Korea | +11.3% | +13.8% | channel_traffic_spike | traffic_source = Search | — |
| C11 | Why did US revenue drop sharply compared with last week? | True | revenue | United States | -26.5% | -25.4% | channel_traffic_drop | traffic_source = Search | — |
| C13 | Total orders dropped this week. Is China the main reason? | True | orders | Site-wide | -12.5% | -9.4% | channel_traffic_drop | traffic_source = Search | China is the main reason for the decline → rejected |
| C14 | Why is China's revenue down so much this week? | True | revenue | China | -19.1% | -12.6% | channel_traffic_drop | traffic_source = Search | — |
| C16 | Why did total orders drop compared with last week? Was it caused by lower traffic? | True | orders | Site-wide | -13.5% | -10.4% | funnel_conversion_drop | browser = Safari | Lower traffic (sessions) caused the decline → rejected |
| C17 | Why did the site-wide conversion rate fall this week? | True | conversion_rate | Site-wide | -8.1% | -8.0% | funnel_conversion_drop | browser = Firefox | — |
| C18 | US revenue is down this week. Did we lose traffic? | True | revenue | United States | -11.2% | -10.0% | funnel_conversion_drop | browser = Chrome | Lost traffic caused the decline → rejected |
| C20 | Is China's conversion rate abnormal this week? What happened? | True | conversion_rate | China | -10.3% | -10.2% | funnel_conversion_drop | browser = Safari | — |
| C21 | Why did Germany's revenue fall this week even though the order count looks about the same? | True | revenue | Germany | -20.6% | -19.6% | aov_drop_basket_size | revenue_decomposition = units_per_order | — |
| C23 | Total revenue dropped this week while orders held up. Did we cut prices? | True | revenue | Site-wide | -16.3% | -13.3% | aov_drop_basket_size | revenue_decomposition = units_per_order | Price cuts (lower unit prices) caused the decline → rejected |
| C24 | France's revenue fell this week. Did France get fewer orders? | True | revenue | France | -19.1% | -17.0% | aov_drop_basket_size | revenue_decomposition = units_per_order | Fewer orders caused the decline → rejected |
| C26 | Why did menswear (Men) revenue decline compared with last week? | True | revenue | Men department | -10.2% | -8.7% | price_drop | category = Outerwear & Coats | — |
| C27 | Why is total revenue down this week when units sold look normal? | True | revenue | Site-wide | -13.1% | -9.9% | price_drop | category = Jeans | — |
| C28 | Menswear revenue is down this week. Is demand for men's products weakening? | True | revenue | Men department | -11.1% | -9.7% | price_drop | category = Jeans | Weaker demand (fewer units sold) caused the decline → rejected |
| C30 | Why did womenswear (Women) revenue drop this week? | True | revenue | Women department | -14.5% | -9.5% | price_drop | category = Jeans | — |
| C31 | Why did the average order shipping time increase this week? | True | avg_ship_days | Site-wide | +21.2% | +21.3% | fulfillment_delay_dc | distribution_center = Houston TX | — |
| C32 | Customers are waiting longer for their packages this week. Why did delivery time go up? | True | avg_delivery_days | Site-wide | +11.1% | +11.1% | fulfillment_delay_dc | distribution_center = Memphis TN | — |
| C34 | Shipping got slower this week. Is it a problem with Brazil's logistics? | True | avg_ship_days | Site-wide | +11.3% | +11.4% | fulfillment_delay_dc | distribution_center = Los Angeles CA | Brazil's logistics are causing the slowdown → rejected |
| C36 | Why did the order cancellation rate rise this week? | True | cancel_rate | Site-wide | +17.2% | +17.2% | country_cancel_spike | country = South Korea | — |
| C37 | More orders were cancelled this week. Is China responsible for the higher cancellation rate? | True | cancel_rate | Site-wide | +22.7% | +22.6% | country_cancel_spike | country = Brasil | China is responsible for the higher cancellation rate → rejected |
| C38 | What is behind this week's increase in cancelled orders? | True | cancel_rate | Site-wide | +13.2% | +13.1% | country_cancel_spike | country = France | — |
| C40 | Why did the cancellation rate of orders from the Search (Google) channel go up this week? | True | cancel_rate | Search channel | +14.9% | +13.8% | country_cancel_spike | country = United Kingdom | — |
| C41 | Why did the site-wide conversion rate drop this week? Did one channel's conversion get worse? | True | conversion_rate | Site-wide | -15.9% | -15.8% | mix_shift | session_source = YouTube | One channel's own conversion got worse → rejected |
| C43 | The site-wide conversion rate jumped this week. Did Email's own conversion improve? | True | conversion_rate | Site-wide | +7.3% | +7.4% | mix_shift | session_source = Email | Email's own conversion improved → rejected |
| C44 | Why did Brazil's conversion rate decline this week? | True | conversion_rate | Brazil | -17.7% | -17.6% | mix_shift | session_source = YouTube | — |
| C46 | Why did US revenue decline compared with last week? Is something wrong with the Facebook channel? | False | revenue | United States | -2.3% | -1.0% | no_anomaly | — | The Facebook channel has a problem (declined) → rejected |
| C47 | Did the US conversion rate drop abnormally this week? | False | conversion_rate | United States | -3.3% | -3.2% | no_anomaly | — | — |
| C48 | Brazil's revenue is up a bit this week. Is that an anomaly driven by Facebook growth? | False | revenue | Brazil | +1.5% | +2.7% | no_anomaly | — | Facebook growth is driving an anomalous increase → rejected |
| C50 | Australia's cancellation rate jumped this week. Does the site-wide cancellation rate show an anomaly? | False | cancel_rate | Site-wide | +2.3% | +2.2% | no_anomaly | — | — |
| C51 | Why did China's order count fall so much compared with last week? | False | orders | China | -8.7% | -1.4% | no_anomaly_calendar_effect | — | — |
| C53 | Traffic from China fell a lot compared with last week. Is something broken? | False | sessions | China | -8.4% | -1.3% | no_anomaly_calendar_effect | — | — |
| C54 | Total orders are down versus last week. Is this an anomaly? | False | orders | Site-wide | -3.9% | -0.4% | no_anomaly_calendar_effect | — | — |
