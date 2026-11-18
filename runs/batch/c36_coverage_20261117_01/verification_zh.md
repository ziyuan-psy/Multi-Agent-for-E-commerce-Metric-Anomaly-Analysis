# C36 订单取消率路径：一次实际运行验收

使用当前提交 `1365258b375622e2f1fb6d3f2be94a94ff7f80a3` 原代码。仅恢复 snapshot_36、加载 snap36.duckdb 并完整运行一次既有串行入口；没有修改代码、自动重跑或运行后修复。gold 只由既有评分器在求解进程结束后读取。

## 数据与执行

snapshot_36 已从 packed 恢复，七张表成功载入，23 项完整性检查通过。DuckDB 与恢复数据沿用现有 gitignore。本次代码未改，没有重新执行单元测试。

## 唯一一次实际运行结果

| 项目 | 结果 |
| --- | --- |
| 实际状态 | failed_checks |
| gold | N/A：没有可评分的最终 prediction，九个字段均未评分 |
| 独立报告一致性 | failed：No valid prediction for report acceptance. |
| 完整验收 | 未通过，求解进程和批跑入口均退出 1 |
| 工具 / 模型调用 | 2 / 5 |
| 输入 token | 53,609 |
| 输出 token | 2,442 |
| 总 token | 56,051 |
| Agent 耗时 | 19.30 秒 |
| 单例进程耗时 | 34.74 秒 |
| 批跑耗时（含评分） | 34.93 秒 |
| 手写 SQL | 未执行；session 模板查询成功一次 |
| HTTP 500 / 超时 / SQL 错误 | 本次均无 |
| 请求日志 | 5 次首尾匹配，request ID 和耗时完整，token 与结果一致 |
| 实际同 Agent 反馈修订 | 2 次，保留原上限；两次均禁用工具 |

课程模型、low、600 秒总时限、120 秒请求超时、15 次工具限制和错误日志均保留。运行 manifest 的代码哈希与验收时一致，并与提交 HEAD 内容一致。gold N/A 没有按零分或部分通过处理。

## 失败原因

1. 仅调用 get_schema 和 get_sessions，后者成功返回全站五个来源 × 九周的 45 行。没有查询 orders 的取消订单数、总订单数、总体取消率或国家明细。
2. 缺少取消率的 current_value、comparison_value、baseline_8p_mean，总体证据绑定失败，result.prediction=null。原始模型 JSON 语法有效；错误前缀 Invalid final JSON 包装的是证据缺失。
3. 原问题指标识别为 cancel_rate，没有变成其他指标，但模型依据 session/转化率稳定就输出 no_anomaly，未得到取消率证据支持。这段原始草稿没有被接受为有效最终预测，不能当作正式评分结果。
4. missing_query_actions 尚未覆盖 cancel_rate；检测到总体证据缺失后仍返回 required_queries=[]，将两个修订回合设为 NONE，模型无法补查。
5. 模型最后声称无法获取数据、需要恢复工具访问；日志显示 session 查询正常、没有 HTTP 或 SQL 报错。修订阶段无法调用工具来自代码的 NONE 模式，并非已证实的外部服务故障。

本次暴露的是订单取消率分析路径的查询和补查路由缺口，未据此修改代码。

## 下一处最小方向（仅记录，未实施）

按字典的 orders 粒度计算 Cancelled orders / all orders，固定原问题的全站范围；补齐总体与国家明细的当前周、上周及当前周之前八个完整周的周均值，并在缺少这些证据时启用补查。取消率不能由 session 转化率或 order_items 退货率替代，主因国家需来自实际查询。

原始模型草稿、请求日志、查询、反馈、报告和评分结果均保留在 C36/。代码保持不变，本次运行与验收记录尚未 commit。
