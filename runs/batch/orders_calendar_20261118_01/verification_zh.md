# C51 orders / China 查询与日历范围：一次实际运行验收

基于提交 `1365258b375622e2f1fb6d3f2be94a94ff7f80a3` 及此前尚未提交的 C36 修正，新增本次订单查询修正。C36 工作及此前 C51 失败记录保持原样。唯一完整运行目录为 C51/，没有自动完整重跑，没有运行后修复代码或覆盖模型结构化判断。gold 仅由既有评分器在求解进程结束后读取。

## 本次最小修改

- 新增 get_orders()，由代码绑定原问题国家；本例固定 orders / China，模型没有国家参数可覆盖。
- 表达式直接读取字典：orders 粒度、orders.created_at 分周、非 Cancelled 订单数；不连接 order_items，不替换为 session 或收入。
- 返回当前周 W45、上周 W44、当前周之前八个完整周 W37-W44 的总量及九周原始数量，缺失周补零。总体字段绑定及独立验收核对八周算术均值。
- orders 补查路由识别缺失 get_orders 证据；原有工具/模型预算及最多两次同 Agent 反馈修订不变。
- 先以八周均值和字典阈值判断异常；正常范围内的环比下降，再核对日历事件国家与比较周重叠、且事件不覆盖当前周。没有匹配比较事件时不接受日历标签；日历事件不覆盖真实的基线异常判断。
- 报告使用查询生成的订单事实句与既有国家/时间匹配日历段落，原始模型文本独立保留供审计。代码没有硬编码本例订单数或读取 gold 作为求解依据。
- 104 项离线测试通过，包括非取消订单、订单与 item 粒度差异、日期边界、零订单周、国家范围、补查、异常判断与环比区分、日历国家/时间正反例、报告一致性及原文保留。

## 唯一一次实际运行

| 项目 | 结果 |
| --- | --- |
| 实际状态 | completed，checks=[] |
| gold | 9/9，acceptance_passed=true |
| 独立报告一致性 | passed，errors=[] |
| 完整验收 | 通过；求解和批跑入口均退出 0 |
| 工具 / 模型调用 | 2 / 4 |
| 输入 token | 35,252 |
| 输出 token | 1,073 |
| 总 token | 36,325 |
| Agent 耗时 | 15.33 秒 |
| 单例进程耗时 | 31.47 秒 |
| 批跑耗时（含评分） | 31.67 秒 |
| HTTP 500 / 超时 / SQL 错误 | 本次均无 |
| 请求日志 | 4 次首尾匹配，request ID、耗时和 token 完整对齐 |
| 实际同 Agent 反馈修订 | 1 次，保留原上限 2 次；完整执行仅 1 次 |

保留课程模型、low、600 秒总时限、120 秒请求超时、15 次工具限制和错误日志。运行 manifest 中代码哈希与验收时一致；复用已通过 23 项完整性检查的同一 snap51.duckdb，文件哈希未改变。

## 实际数值与日历判断

中国本周非取消订单 728，上周 797，当前周之前八周均值 738.375。相对基线变化 -1.4051%，未超过 5% 阈值；环比下降约 -8.6575%，只用于描述比较。

匹配的公开日历事件为 China Double-11 pre-sale，国家 China，时间 2026-10-26 至 2026-11-01，覆盖 comparison_period 与 baseline，不覆盖当前周。当前订单处于基线正常范围，最终模型选择 no_anomaly_calendar_effect、anomaly_exists=false、main_driver=null，全部与 gold 相符。

执行顺序为 get_schema、get_orders。get_orders 在首次草稿前成功返回九周数据，未查询 session 或收入。模型首稿选 no_anomaly；代码反馈指出已匹配的国家/比较周日历上下文，模型在一次禁用工具的修订中自行改为 no_anomaly_calendar_effect。程序没有覆盖该标签，也没有改写驱动、异常布尔值或假设判断。

新增缺失查询路由本次无需触发，已由离线测试验证。实际发布事实句：

> China's non-cancelled order count was within the normal range relative to its eight-week baseline. Its count was below the comparison week.

原始模型 conclusion 含日历措辞，保存在 prediction/model_prediction/final_text、model_prose_checks 和 events.json 中；发布事实句单独保存在 report_prose，日历事件及日期由代码段落呈现。订单数单位为 count。日历匹配支持比较语境，报告保留匹配本身不证明完整因果关系的限定。

本次是一例训练用例验收，不代表未见测试集表现或稳定性估计。C36 与 C51 的代码、测试及运行验收记录尚未 commit。
