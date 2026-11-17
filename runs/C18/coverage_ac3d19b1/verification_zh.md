# C18 单次完整覆盖运行验收

运行目录：`runs/C18/coverage_ac3d19b1`。代码版本：`4db9c3cd619f84a63e5084ee12e33d688b5d4463`，当前分支 `feature/single-agent-evaluation`。

实际状态 **failed_checks**，gold **4/9**，完整验收 **未通过**，独立报告一致性 **未通过**。保留原始状态和全部查询、请求、修订记录，没有离线改写结果。

| 项目 | 记录 |
| --- | ---: |
| 工具调用 | 7 / 15 |
| 模型请求 | 10 |
| 输入 token | 112,892 |
| 输出 token | 5,410 |
| 总 token | 118,302 |
| 分析耗时 | 44.36 秒 |
| SQL 执行错误 | 0 |
| HTTP 错误 / 超时 | 0 / 0 |

保留课程模型 `@30875-fall26-openai/gpt-5-nano`、low、600 秒总时限、单请求 120 秒、零自动重试、15 工具/18 请求/120,000 观测 token 预算、现有错误日志。使用原有同 Agent 两次反馈修订，没有第二个 Agent。本次仅完整运行一次，未改代码、未额外重跑。十个模型请求均有开始/结束日志、返回 request ID 和用量，合计与 result.json 一致。耗时来自原始 stats.seconds，不含数据恢复、导入启动和离线评分。

## Gold 对照

| 字段 | 实际输出 | Gold | 通过 |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 41157.2577777778 | 41619.68625 | False |
| comparison_period_value | 42195.43999999998 | 42195.44 | True |
| current_period_value | 37457.83000000003 | 37457.83 | True |
| root_cause_type | channel_traffic_drop | funnel_conversion_drop | False |
| main_driver.dimension | traffic_source | browser | False |
| main_driver.value | Organic | Chrome | False |
| hypothesis_check.verdict | supported | rejected | False |

## 失败原因与已保存证据

- 总体 Q2 的 `AVG(revenue)` 把当前周也纳入均值，得到九周平均 41,157.2578；gold 八周基线为 41,619.68625。当前收入 37,457.83 与对比收入 42,195.44 正确。代码绑定了 SQL 值，但不会自动纠正 SQL 的统计口径。
- 渠道 Q3 将八周收入之和直接作为 `baseline_revenue`，遗漏除以八。校验发现渠道基线和总体基线无法对齐；两次修订重复执行 session 工具，没有修正收入 SQL。
- 模型最终误判为流量下降、Organic 渠道，并支持用户“是否丢失流量”的假设。Gold 为 `funnel_conversion_drop`、`browser=Chrome`、假设 `rejected`。本轮只获得渠道/周粒度 session 数据，未执行浏览器拆解。
- 保存的 session 查询可汇总出：当前总会话 1943、对比期 1978、八周均值 1951.875，相对基线 -0.45%；总转化率当前 25.53%、对比期 28.51%。这些是运行后对已保存结果的汇总，不会回写 Agent 的输出。
- 报告检查仍检出模型的 `calendar-only blip` 措辞；美国没有匹配的已记录日历事件。渠道贡献总量也未对齐。失败报告仅供诊断，基于错误基线生成的贡献段落不能作为有效分析结论。

源代码与运行前 SHA256 一致；本次运行文件的密钥扫描通过。未修改 Agent、评分器或配置，因此没有重复运行已通过的离线测试。仅新增 C18 数据库（忽略文件）与运行验收记录；文档补记此次覆盖结果。未 commit 或 push。
