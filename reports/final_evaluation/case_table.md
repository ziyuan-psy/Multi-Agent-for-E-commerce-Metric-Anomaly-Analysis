# Per-case content diagnostics

Counts cover only applicable required fields. Extra hypotheses on no-hypothesis cases are ignored. TP/FP/FN/TN describe saved flags, including unpublished drafts. U means no saved flag, not normal. Original runtime statuses remain visible.

| Case | Gold type | Fixed SQL | Single agent | Two agents |
| --- | --- | --- | --- | --- |
| C03 | category_return_spike | U+; 0/8 fields; stopped | TP; 7/8 fields; completed | TP; 7/8 fields; completed |
| C05 | category_return_spike | U+; 0/9 fields; stopped | FN; 4/9 fields; completed | FN; 4/9 fields; completed |
| C09 | channel_traffic_spike | U+; 0/9 fields; stopped | TP; 6/9 fields; completed | TP; 2/9 fields; failed_checks |
| C12 | channel_traffic_drop | U+; 0/9 fields; stopped | TP; 8/9 fields; failed_checks | TP; 9/9 fields; completed |
| C15 | channel_traffic_drop | U+; 0/8 fields; stopped | TP; 6/8 fields; failed_checks | TP; 6/8 fields; failed_checks |
| C19 | funnel_conversion_drop | U+; 0/8 fields; stopped | TP; 5/8 fields; failed_checks | TP; 5/8 fields; failed_checks |
| C22 | aov_drop_basket_size | U+; 0/8 fields; stopped | TP; 2/8 fields; failed_checks | TP; 5/8 fields; failed_checks |
| C25 | aov_drop_basket_size | U+; 0/8 fields; stopped | TP; 5/8 fields; failed_checks | TP; 8/8 fields; completed |
| C29 | price_drop | TP; 6/8 fields; completed | TP; 5/8 fields; completed | TP; 6/8 fields; failed_checks |
| C33 | fulfillment_delay_dc | FN; 0/8 fields; completed | FN; 0/8 fields; completed | FN; 0/8 fields; failed_checks |
| C35 | fulfillment_delay_dc | U+; 0/8 fields; stopped | FN; 1/8 fields; failed_checks | FN; 1/8 fields; failed_checks |
| C39 | country_cancel_spike | U+; 0/8 fields; stopped | TP; 8/8 fields; completed | TP; 7/8 fields; failed_checks |
| C42 | mix_shift | TP; 8/8 fields; completed | TP; 8/8 fields; completed | TP; 8/8 fields; completed |
| C45 | mix_shift | TP; 9/9 fields; completed | TP; 9/9 fields; completed | TP; 9/9 fields; completed |
| C49 | no_anomaly | U-; 0/8 fields; stopped | FP; 1/8 fields; completed | FP; 1/8 fields; failed_checks |
| C52 | no_anomaly_calendar_effect | U-; 0/8 fields; stopped | TN; 7/8 fields; completed | TN; 7/8 fields; failed_checks |
| C55 | no_anomaly_calendar_effect | U-; 0/9 fields; stopped | TN; 4/9 fields; failed_checks | TN; 5/9 fields; failed_checks |
