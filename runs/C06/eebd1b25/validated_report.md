# C06 单 Agent 验证结果

结果：实际运行完成，修正等价列名校验后通过；九项结构化 gold 核对全部通过。

原始模型预测、SQL 和运行统计均未修改。原运行被校验器误拒绝，原因仅为 purchases / purchase_sessions 列名差异；离线复核没有新增模型调用。

实际运行：8/15 次工具调用，11 次模型调用，67.99 秒。

## 结构化结果

| field | actual | gold | passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| root_cause_type | channel_traffic_spike | channel_traffic_spike | True |
| current_period_value | 32069.52000000012 | 32069.52 | True |
| comparison_period_value | 27319.890000000065 | 27319.89 | True |
| baseline_8p_mean | 27004.906250000065 | 27004.90625 | True |
| main_driver.dimension | traffic_source | traffic_source | True |
| main_driver.value | Facebook | Facebook | True |
| hypothesis_check.verdict | rejected | rejected | True |

## Facebook 会话证据

| wk | channel | sessions | purchases | conversion_rate |
| --- | --- | --- | --- | --- |
| 2026-09-07T00:00:00 | Facebook | 360 | 90 | 0.25 |
| 2026-09-14T00:00:00 | Facebook | 352 | 88 | 0.25 |
| 2026-09-21T00:00:00 | Facebook | 356 | 89 | 0.25 |
| 2026-09-28T00:00:00 | Facebook | 364 | 91 | 0.25 |
| 2026-10-05T00:00:00 | Facebook | 356 | 89 | 0.25 |
| 2026-10-12T00:00:00 | Facebook | 356 | 89 | 0.25 |
| 2026-10-19T00:00:00 | Facebook | 356 | 89 | 0.25 |
| 2026-10-26T00:00:00 | Facebook | 364 | 91 | 0.25 |
| 2026-11-02T00:00:00 | Facebook | 612 | 153 | 0.25 |

Facebook 上周 364 个会话，本周 612 个会话；各周转化率均为 25%，支持流量增长的解释。

## 使用范围

本次只验证 C06。模型原文对 Google “没有下降”的表述过于绝对：其收入环比轻微下降约 0.7%，但相对八周基线约 +1.0%，不构成异常下降。原始预测保留用于后续自然语言报告评测。
本次不代表完整报告评分、测试集表现或多次运行稳定性。

详细记录：result.json、queries.json、events.json、validation.json。
