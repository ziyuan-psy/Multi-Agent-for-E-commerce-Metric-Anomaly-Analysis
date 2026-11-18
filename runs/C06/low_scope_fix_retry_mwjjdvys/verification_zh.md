# C06：任务指标与范围固定后的完整实跑验收

## 结论

已确认原始运行状态 completed，checks=[]，最终结构化 gold 9/9。原始 result.json 由本次 Agent 运行直接生成；未改写状态、答案、SQL 或日志，未用离线重验替代运行通过。

补查 session 前后，两版 JSON 的 metric 都为 revenue，三个总体值也保持为巴西总收入；此前切换为 sessions 或 Facebook-only 收入的问题在本次成功运行中没有出现。

## 最小改动

- Agent 每次模型指令与修订消息都附原始问题，并明确保持目标指标与总体范围。
- 对 current_period_value、comparison_period_value、baseline_8p_mean 添加总体含义说明。
- session/conversion 仅补充主因机制证据；保留已经正确的总体金额。
- SQL 工具、校验函数、数据、课程模型、low、600 秒时限、错误日志及全部预算维持原设置。

16 项既有离线检查通过；没有新增 Agent、工具或流程框架。

## 成功实跑用量

| 指标 | 结果 |
| --- | ---: |
| 原始状态 | completed |
| Gold | 9/9 |
| 耗时 | 32.31 秒 |
| 模型请求 | 5 |
| 工具调用 | 3/15（schema + 两条 SQL） |
| SQL 成功 / 错误 | 2 / 0 |
| 输入 token | 39,553 |
| 输出 token | 3,378 |
| 总 token | 42,931 |
| HTTP 500 / 超时 | 0 / 0 |

## Gold 核对

| 字段 | Agent 最终答案 | Gold | 通过 |
| --- | --- | --- | --- |
| metric | revenue | revenue | 是 |
| anomaly_exists | True | True | 是 |
| baseline_8p_mean | 27004.906249999978 | 27004.90625 | 是 |
| comparison_period_value | 27319.889999999985 | 27319.89 | 是 |
| current_period_value | 32069.519999999982 | 32069.52 | 是 |
| root_cause_type | channel_traffic_spike | channel_traffic_spike | 是 |
| main_driver.dimension | traffic_source | traffic_source | 是 |
| main_driver.value | Facebook | Facebook | 是 |
| hypothesis_check.verdict | rejected | rejected | 是 |

## 主因与渠道机制

Q2 返回各渠道本周、上周、八周周均和收入增量，并给出巴西总体值。Facebook 本周收入 11740.23，八周周均 6689.70375，增量 5050.52625，计算贡献占比约 99.72%，为最大增长贡献者。

| Facebook | 上周 W44 | 本周 W45 |
| --- | ---: | ---: |
| sessions | 364 | 612 |
| purchase_sessions | 91 | 153 |
| conversion_rate | 25% | 25% |

Q3 按 events 中的 session_id 去重，并保留 session_source 和 week_start；上述证据支持 Facebook 流量增加，转化率基本不变。

## 两次完整实跑均保留

本轮使用同一份修正后的代码实跑两次，两次之间未改代码、模型参数、时限或预算。

| 实跑 | 原始状态 | Gold | 耗时 | 模型请求 | 工具 | 已报告 token |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 首次 | failed_checks：session SQL 错误 | 9/9 | 62.18 秒 | 10 | 7 | 99,948 |
| 第二次 | completed | 9/9 | 32.31 秒 | 5 | 3 | 42,931 |

本轮合计 15 次模型请求、10 次工具调用，已报告 142,879 token（输入 132,943，输出 9,936）。首次失败仍保留为失败，未计为完成。

同一代码仍出现过失败，因此本次证明已有一轮实际 completed + gold 9/9，不代表稳定性已经验证。

## 报告文本的剩余问题

最终 hypothesis_check.evidence 将 Adwords 的 547 / 553 称为 revenue；这两个值来自 Q3，实际是 sessions。Q2 中 Search 的收入为本周 12340.43、上周 12428.52。该措辞错误已记录；9/9 仅指结构化字段，不能等同于完整文字报告无误。

## 保留的设置与原始文件

reasoning_effort=low；总时限 600 秒；timeout=120；max_completion_tokens=16384；num_retries=0；工具 15 次；模型请求 18 次；120000 已观察 token 预算。

- result.json：原始 completed 状态和最终答案。
- queries.json / events.json / requests.jsonl / report.md：本次原始查询、反馈、日志和报告。
- gold_check.json：仅运行结束后读取 gold 的核对。
- verification.json：实际通过结论、渠道证据、原始文件哈希与两次用量。
- provenance.json：源码及运行设置哈希。

运行前后源码哈希一致，所有模型请求均返回用量及请求标识。Gold 未传给求解 Agent。
