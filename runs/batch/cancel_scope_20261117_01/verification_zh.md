# C36 orders 取消率与补查路由修正：一次实际运行验收

基于提交 `1365258b375622e2f1fb6d3f2be94a94ff7f80a3` 的未提交最小修改。唯一完整运行目录为 `C36/`；没有自动完整重跑，没有运行后修复代码或覆盖模型结构化判断。此前 c36_coverage_20261117_01 的失败记录保留原样。gold 仅在求解进程结束后由既有评分器读取。

## 修改范围

- 复用现有比率查询，新增 get_cancel_rates 的 overall / country 两个视图。表达式直接读取字典 cancel_rate：按 orders.created_at 分周，Cancelled orders / all orders，不连接 order_items，不使用 session 转化率。
- 运行工具固定原问题范围，本例为全站；国家维度只是明细，不替换总体 headline。
- 当前周 W45、上周 W44、之前八个完整周 W37-W44 沿用现有日历。基线为八个周取消率的算术平均，不是把八周订单合并后计算比例；并检查八周有效覆盖。
- 校验总体与国家的取消订单数、全部订单数在三个时段对齐，归因候选来自实际 rate/mix effects；模型自行选择 country_cancel_spike 与国家名称，代码不覆盖判断。
- cancel_rate 补查路由要求缺失的总体/国家证据；证据充分时仅允许修订文本/判断。报告复用代码事实句、百分比与订单数量单位表，保留原始模型文本供审计。
- 99 项离线测试通过，覆盖订单与 item 粒度、包含取消订单的分母、全站范围、日期边界、八周周均值、补查、错误国家/机制/范围/计数/基线覆盖、报告呈现及原文保留。

## 唯一一次实际运行

| 项目 | 结果 |
| --- | --- |
| 实际状态 | completed，checks=[] |
| gold | 9/9，acceptance_passed=true |
| 独立报告一致性 | passed，errors=[] |
| 完整验收 | 通过；求解和批跑入口均退出 0 |
| 工具 / 模型调用 | 4 / 5 |
| 输入 token | 48,169 |
| 输出 token | 898 |
| 总 token | 49,067 |
| Agent 耗时 | 14.58 秒 |
| 单例进程耗时 | 27.68 秒 |
| 批跑耗时（含评分） | 27.82 秒 |
| HTTP 500 / 超时 | 本次均无 |
| SQL 拦截 | 1 次无效占位 SQL；两个取消率模板均成功 |
| 请求日志 | 5 次首尾匹配，request ID、耗时及 token 完整对齐 |
| 实际同 Agent 反馈修订 | 0 次，保留原上限 2 次；完整执行仅 1 次 |

课程模型、low、600 秒总时限、120 秒请求超时、15 次工具限制和错误日志不变；manifest 的代码哈希与验收时一致。复用已通过 23 项完整性检查的 snap36.duckdb，文件哈希未改变。

## 查询与模型判断

全站本周取消率 14.047231270%（345 / 2456），上周 11.981205951%，八周均值 11.990495939%，与 gold 相符。

模型最终自行返回 `country_cancel_spike / country / South Korea`。该国本周取消率 50.381679389%，上周 12.030075188%，八周均值 12.017852496%。国家名称和数值来自实际查询，没有写入运行代码作为答案。

执行顺序：get_schema、get_cancel_rates(overall)、run_sql、get_cancel_rates(country)。其中 run_sql 只提交了 -- placeholder，被 Only one SELECT/CTE statement is allowed. 拦截，没有执行数据查询。模型随后在同一次 ReAct 运行中使用国家模板，首份最终 JSON 即通过校验；没有整例重跑或程序反馈修订。

两个取消率视图均在首次草稿前取得；新增缺失查询路由本次无需触发，其行为已由离线测试验证。

发布结论：

> South Korea's own order cancellation rate was above its eight-week baseline.

原始模型 conclusion 的排名措辞保存在 result.json 的 prediction/model_prediction/final_text、model_prose_checks 和 events.json 中；发布结论单独保存在 report_prose。结构化判断没有被代码改写。报告取消率单位为 %、取消订单数和全部订单数单位为 count，独立报告验收通过。

本次是一例训练用例验收，不代表未见测试集表现或稳定性估计。代码、测试与运行验收记录尚未 commit。
