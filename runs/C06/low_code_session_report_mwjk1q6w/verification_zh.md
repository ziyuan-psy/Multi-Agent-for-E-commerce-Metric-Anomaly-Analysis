# C06：固定 session 查询与代码填充数字的完整验收

## 实跑结论

本轮仅完整实跑一次。原始 result.json 状态为 completed、checks=[]；最终结构化 gold 9/9。所有显示的关键数字及单位均由代码从查询结果生成，26 条数字事实已逐项与原始查询核对，通过单位检查。原始输出未改写。

## 最小实现变化

- 新增 get_sessions(country)，由代码执行已有已验证模板，国家参数绑定为 ?；模型不能改写模板。直接用 run_sql 访问 events 会被要求使用该工具。一次固定查询仍只计一次工具调用。
- 新增 reporting.py：将三个总体数值绑定到实际 SQL 的总体列；生成带 metric、unit、evidence_id 的报告事实表。
- 模型只生成分类判断及定性解释。解释字段中的数字、货币符号和百分号会被程序拒绝；最终报告的数字、单位和格式由代码填充。
- 保留单 Agent；low、600 秒总时限、错误日志、15 次工具、18 次模型请求、120000 已观察 token、timeout=120、max_completion_tokens=16384、num_retries=0 均保持原值。

22 项离线检查通过，包括参数绑定、单次工具计数、session 去重与时间边界、旧的会话数误标收入回归测试。

## 实跑用量

| 指标 | 本次结果 |
| --- | ---: |
| 原始状态 | completed |
| Gold | 9/9 |
| 耗时 | 37.50 秒 |
| 模型请求 | 7 |
| 工具调用 | 5/15 |
| SQL 成功 / 错误 | 4 / 0 |
| 输入 token | 63,779 |
| 输出 token | 4,069 |
| 总 token | 67,848 |
| HTTP 500 / 超时 | 0 / 0 |

## Gold 核对

| 字段 | 最终系统结果 | Gold | 通过 |
| --- | --- | --- | --- |
| metric | revenue | revenue | 是 |
| anomaly_exists | True | True | 是 |
| baseline_8p_mean | 27004.906250000065 | 27004.90625 | 是 |
| comparison_period_value | 27319.890000000065 | 27319.89 | 是 |
| current_period_value | 32069.52000000012 | 32069.52 | 是 |
| root_cause_type | channel_traffic_spike | channel_traffic_spike | 是 |
| main_driver.dimension | traffic_source | traffic_source | 是 |
| main_driver.value | Facebook | Facebook | 是 |
| hypothesis_check.verdict | rejected | rejected | 是 |

这次三个数值字段由代码绑定，不是让模型生成金额后评分；9/9 是 Agent 加工具和报告代码的系统验收结果，不应当作纯模型算术能力分数。result.json 的 model_prediction 保留模型原始输出，prediction 保留绑定后的最终系统结果。

## Session 模板执行

Q3 的 tool=get_sessions，参数为 [Brasil]，query 使用 u.country = ?。执行代码保留按 session_id 聚合、按 week_start / session_source 分组；本次没有 session SQL 解析或分组错误。

| Facebook | 上周 W44 | 本周 W45 |
| --- | ---: | ---: |
| sessions | 364 | 612 |
| purchase_sessions | 91 | 153 |
| conversion_rate | 25% | 25% |

## 报告单位检查

逐条核对 report_facts.json 的 26 条事实：金额来自 revenue 列，sessions 来自会话计数列，conversion_rate 由比例按百分数显示，收入增量贡献由当前收入减基线计算。每条事实保留查询证据 ID。

| Google/Search 指标 | 单位 | 上周 | 本周 |
| --- | --- | ---: | ---: |
| revenue | money | 12,428.52 | 12,340.43 |
| sessions（Adwords） | sessions | 553 | 547 |
| purchase_sessions（Adwords） | sessions | 166 | 164 |
| conversion_rate（Adwords） | % | 30.02 | 29.98 |

报告未把 547 / 553 称作收入。模型解释段没有数字，所有表中数字来自代码；未发现关键数字的单位错误。数据字典只指定 money，未指定具体币种，因此报告明确使用 money，未自行添加 USD 或其他货币符号。

范围和单位由代码及来源核对保证；定性解释仍是模型生成，未声称所有因果措辞均已自动验证。

## 原始文件

- result.json：本次原始 completed 状态、model_prediction 与最终 prediction。
- report.md：代码生成的最终报告，可直接阅读。
- report_facts.json：所有带单位与来源的数值事实。
- queries.json：固定 session 查询、绑定参数及其他 SQL 结果。
- events.json / requests.jsonl：原始解释、修订反馈、request ID、耗时及用量。
- gold_check.json：运行结束后的 gold 核对。
- verification.json：26 条逐项单位核对及原始文件哈希。
- provenance.json：运行源码及设置。

Gold 只在运行结束后离线读取，未传给求解 Agent，也未用于填充报告。
