# C06 归因修正：原始结果离线重验通过

保留 low、600 秒总时限、120 秒请求超时、16384 输出 token、零自动重试、15 次工具、18 次模型请求、120000 已观察 token 预算，以及原有错误日志。

本次修正在现有两工具和程序检查内完成：收入主因由当前收入减八周周均基线的增量贡献选择，完整渠道结果与总量核对；会话证据必须标明映射后的渠道并覆盖本周和上周。没有新增 Agent 或工具。

## 验收结论

保存的最终答案和 SQL 证据经修正后的检查离线重验通过，结构化 gold 9/9。没有把 gold 传给求解 Agent。16 项离线测试全部通过。

原始 result.json 的状态仍保留为 failed_checks。当时检查要求每张归因结果都含 comparison_revenue，因而忽略了有效的 Q5，并选中了较早、错误地使用八周总和的 Q3。现在以 Q5 的完整本周/基线数值计算贡献；上周列存在时核对，不强制它出现在基线归因查询里。检查仍要求完整范围、合法增量及贡献比例、正确的主因选择，以及该渠道两周的 session 和转化率证据。

原始答案、SQL、日志和统计没有改写；validation.json 保存离线重验结论及原始文件哈希。该重验没有发起模型请求。

## 最终验证运行用量

| 指标 | 结果 |
| --- | ---: |
| 耗时 | 69.61 秒 |
| 模型请求 | 9 |
| 工具调用 | 6/15 |
| SQL 成功 / 错误 | 4 / 1 |
| 输入 token | 76,234 |
| 输出 token | 7,421 |
| 总 token | 83,655 |
| HTTP 500 / 超时 | 0 / 0 |

## Gold 结构化字段

| 字段 | 原始最终答案 | Gold | 通过 |
| --- | --- | --- | --- |
| metric | revenue | revenue | 是 |
| anomaly_exists | True | True | 是 |
| baseline_8p_mean | 27004.90625 | 27004.90625 | 是 |
| comparison_period_value | 27319.89 | 27319.89 | 是 |
| current_period_value | 32069.52 | 32069.52 | 是 |
| root_cause_type | channel_traffic_spike | channel_traffic_spike | 是 |
| main_driver.dimension | traffic_source | traffic_source | 是 |
| main_driver.value | Facebook | Facebook | 是 |
| hypothesis_check.verdict | rejected | rejected | 是 |

## 收入增量与流量机制

Facebook 当前收入 11740.23，八周周均 6689.70375，增量 5050.52625，占总收入相对基线增量约 99.72%（Q5）。主因由增量选择，未采用收入规模排序，也未写死 Facebook。

| Facebook | 上周 W44 | 本周 W45 |
| --- | ---: | ---: |
| sessions | 364 | 612 |
| purchase_sessions | 91 | 153 |
| conversion_rate | 25% | 25% |

Q6 查询按 session_id 去重并明确过滤 Facebook，支持会话增长而非转化率上升的解释。

Search 实际收入 12428.52 → 12340.43，环比 -0.71%，相比八周均值 +0.95%。拒绝“Google 下降造成整体收入上涨”的假设，不应表述为 Google 完全没有下降。

本次 9/9 仅指结构化字段。原始最终文字对 Google 的解释仍较简略；这里补充的环比/基线区分是开发者根据原始 SQL 的复核说明，不是修改过的 Agent 答案，也不代表完整文本质量已评分。

## 两次实跑记录

本轮共实跑两次，均保留原始记录。

| 运行 | 原始状态 | 耗时 | 模型请求 | 工具 | 已报告 token |
| --- | --- | ---: | ---: | ---: | ---: |
| 初次 | stopped：原有 token 预算 | 72.95 秒 | 12 | 11 | 124,320 |
| 修正别名误报后的验证 | failed_checks：比较列要求过严；离线重验通过 | 69.61 秒 | 9 | 6 | 83,655 |

两次已报告合计 207,975 token（输入 193,234，输出 14,741），共 21 次模型请求。没有第三次实跑。首次预算在请求之间检查，返回用量累计 124320 后阻止了下一次请求；没有提高预算。

首次草稿的 9 项结构化字段也匹配 gold，但缺少有效 session 查询，不能记为验收通过。

## 文件

- result.json / queries.json / events.json / requests.jsonl / report.md：未改写的原始运行记录。
- gold_check.json：当前检查与 gold 的离线核对。
- validation.json：明确的重验通过记录、源代码哈希与原始记录哈希。
- provenance.json：实跑时的源码和请求参数。
- validated_report.md：本说明。

所有成功请求均保存 request ID、Portkey trace ID、耗时和用量。本轮未复现 HTTP 500；两次运行不能推断一般错误率。
