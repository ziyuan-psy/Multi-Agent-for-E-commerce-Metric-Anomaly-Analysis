# Train / test split

Stratified by anomaly type (root_cause_type): 55 cases, 38 train / 17 test (30.9% test).

| anomaly type | cases | train | test |
|---|---:|---|---|
| category_return_spike | 5 | C01, C02, C04 | C03, C05 |
| channel_traffic_spike | 5 | C06, C07, C08, C10 | C09 |
| channel_traffic_drop | 5 | C11, C13, C14 | C12, C15 |
| funnel_conversion_drop | 5 | C16, C17, C18, C20 | C19 |
| aov_drop_basket_size | 5 | C21, C23, C24 | C22, C25 |
| price_drop | 5 | C26, C27, C28, C30 | C29 |
| fulfillment_delay_dc | 5 | C31, C32, C34 | C33, C35 |
| country_cancel_spike | 5 | C36, C37, C38, C40 | C39 |
| mix_shift | 5 | C41, C43, C44 | C42, C45 |
| no_anomaly | 5 | C46, C47, C48, C50 | C49 |
| no_anomaly_calendar_effect | 5 | C51, C53, C54 | C52, C55 |
