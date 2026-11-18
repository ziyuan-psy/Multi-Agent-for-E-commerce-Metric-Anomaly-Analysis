# C21 单次完整覆盖运行验收

目录：`runs/C21/coverage_3afaab96`。代码版本：`f31d81c6cb5b6ad7d515f30f3a30987cee8e9fe9`。分支：`feature/single-agent-evaluation`。

原始状态 **failed_checks**，gold **5/9**，完整验收 **未通过**，独立报告一致性检查 **未通过**。没有离线改写状态或追加运行。

| 项目 | 实际记录 |
| --- | ---: |
| 工具调用 | 4 / 15 |
| 模型请求 | 7 |
| 输入 token | 76,521 |
| 输出 token | 2,614 |
| 总 token | 79,135 |
| 分析耗时 | 32.68 秒 |
| SQL 执行错误 | 0 |
| HTTP 错误 / 超时 | 0 / 0 |

课程模型、low、600 秒总时限、单请求 120 秒、零自动重试、输出上限 16,384、15 工具/18 模型请求/120,000 观测 token 预算、错误日志全部保留。七个模型请求均有起止日志、返回 request ID 和用量，合计与 result.json 一致。使用原有同 Agent 两次修订；最后一次失败反馈也被保存，因此 code_feedback 记录为三条，不代表执行了第三次修订。耗时来自 stats.seconds，不含数据恢复、导入启动和离线评分。

## Gold 对照

| 字段 | 实际输出 | Gold | 通过 |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 7656.364999999997 | 7656.365 | True |
| comparison_period_value | 7755.0599999999995 | 7755.06 | True |
| current_period_value | 6154.989999999999 | 6154.99 | True |
| root_cause_type | channel_traffic_drop | aov_drop_basket_size | False |
| main_driver.dimension | traffic_source | revenue_decomposition | False |
| main_driver.value | Search | units_per_order | False |
| hypothesis_check.verdict | supported | None | False |

当前德国收入 **6,154.99**，对比期 **7,755.06**，八周均值 **7,656.365**，三项均与 gold 匹配。指标及异常标志也正确。

## 未通过的原因

- Agent 只执行 schema、两次 get_revenue 和一次默认渠道 get_sessions，没有查订单数、件数、客单价、每单件数或单件价格，因而未进入收入分解路径。它仍选择 `channel_traffic_drop` / `traffic_source=Search`。
- 实际查询的 Search/Adwords 会话数相对自身八周均值变化为 +0.06%，转化率变化为 +0.14%，不支持所声称的流量下降。运行校验因此拒绝了该原因。
- Gold 为 `aov_drop_basket_size`，主因 `revenue_decomposition=units_per_order`。这是按 gold 的对照结果；本轮 Agent 没有执行收入分解 SQL，不能把 gold 当成它自行查证过的发现。
- 另有输出约束缺口：当前 metric_dictionary.dimension_labels 和原生输出 schema 的合法维度不包含 gold 使用的 `revenue_decomposition`。该表示目前无法由现有 schema 输出；本次只记录，不修改。
- 原问题没有明确提出原因假设。模型却把整句问题作为假设并标为 supported；gold 的 hypothesis_check 为空，对应评分器要求空 hypothesis 与 not_applicable。
- 最终 conclusion 仍含渠道贡献措辞，被独立报告规则拦截。代码生成的收入数字与渠道贡献描述不能替代对真实机制的查证；失败报告仅供诊断。

源代码与运行前 SHA256 一致，原始模型分类字段没有被代码覆盖，密钥扫描通过。本次没有改 Agent、配置、评分器或测试，也没有额外完整重跑。此前 48 项测试通过的代码哈希与当前完全一致，因此不重复运行测试。新增数据文件被 Git 忽略；结果、日志和验收说明已保存。未 commit 或 push。
