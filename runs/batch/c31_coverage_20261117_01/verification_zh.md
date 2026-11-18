# C31 发货时长路径：一次实际运行验收

使用当前提交 `06816856460b9c0c48f71a457df81c8ce6cbac4c` 原代码。仅恢复 snapshot_31、加载 snap31.duckdb 并运行一次既有串行入口；没有改代码、自动重跑或进行运行后修复。gold 只由既有评分器在求解进程结束后读取。

## 数据与执行

snapshot_31 已从 packed 恢复，七张表成功载入，23 项完整性检查通过。DuckDB 文件及恢复数据沿用现有 gitignore，不纳入代码提交。本次没有代码修改，未重新执行单元测试。

## 唯一一次实际运行结果

| 项目 | 结果 |
| --- | --- |
| 实际状态 | failed_checks |
| gold | N/A：没有可评分的最终 prediction；九个评分字段均未评分 |
| 报告一致性 | failed：No valid prediction for report acceptance. |
| 完整验收 | 未通过，求解进程和批跑入口均退出 1 |
| 工具 / 模型调用 | 6 / 9 |
| 输入 token | 109,080 |
| 输出 token | 3,680 |
| 总 token | 112,760 |
| Agent 耗时 | 26.67 秒 |
| 单例进程耗时 | 40.79 秒 |
| 批跑耗时（含评分） | 40.98 秒 |
| SQL | 手写 SQL 四次，一次成功、三次失败；session 模板另执行成功一次 |
| HTTP 500 / 超时 | 本次均无 |
| 请求日志 | 9 次请求首尾匹配，request ID 和耗时完整，token 对齐 |
| 实际同 Agent 反馈修订 | 2 次，保留原上限；两次均禁用工具 |

课程模型、low、600 秒总时限、120 秒请求超时、15 次工具限制和错误日志均保留。manifest 中代码哈希与运行后代码一致，也与提交 HEAD 的内容一致。运行记录未改写为 completed，gold N/A 没有按零分或部分通过处理。

## 失败原因

1. 三次手写 SQL 先后出现作用域中不存在的 oi 别名、无效 JULIANNATECH:= 语法以及未定义 week_start 字段。
2. 第四次 SQL 执行成功，但只返回按周的 week_start、avg_ship_days，没有 current_value、comparison_value、baseline_8p_mean 三个总体字段，导致 headline 绑定失败，result.prediction=null。原始模型 JSON 本身语法有效；错误前缀 Invalid final JSON 包装了这个证据绑定错误。
3. 成功 SQL 的计算口径也有问题：使用 orders.shipped_at 和 DATE_DIFF('day')，而字典要求在 order_items 粒度用 oi.created_at 到 oi.shipped_at 的秒差除以 86400，计算已发货 items 的平均天数。查询没有限定固定的当前周/上周/八周基线区间。
4. 没有查询配送中心明细，原始模型草稿的主因值始终为 Unknown，不能视为有效定位。
5. 现有 missing_query_actions 尚未覆盖 avg_ship_days；在提示总体证据缺失后仍返回 required_queries=[]，并将两个修订回合设为 NONE。模型只能改写文本，无法补齐总体与配送中心查询。

这次暴露了发货时长分析路径的查询和补查路由缺口。本次没有据此改代码。

## 下一处最小方向（仅记录，未实施）

固定原问题的 avg_ship_days 和全站范围，按字典的 item 时间戳及秒差口径生成总体和配送中心查询，使用原来的当前周、上周及八周均值；只有缺少这些查询证据时才启用补查。主因配送中心必须来自实际查询，不能使用 Unknown。

原始草稿、SQL 错误、成功查询、反馈、请求日志和评分结果均保留在 C31/。代码保持不变，本次运行与验收记录尚未 commit。
