# C31 发货时长口径与补查路由修正：一次实际运行验收

基于提交 `06816856460b9c0c48f71a457df81c8ce6cbac4c` 的未提交最小修改。唯一完整运行目录为 `C31/`；没有自动完整重跑，没有运行后修复代码或覆盖模型结构化判断。之前 c31_coverage_20261117_01 的失败记录保持原样。gold 仅由既有评分器在求解进程结束后读取。

## 修改范围

- 复用现有比率查询框架，新增 get_shipping_times 的 overall / distribution_center 两个视图。计算表达式直接读取 metric_dictionary 的 avg_ship_days 定义：以 order_items 为粒度，oi.created_at 到 oi.shipped_at 的秒差 / 86400，除以已发货 items 数量。
- 原问题的 metric 和范围固定；本例为全站，无国家筛选。配送中心通过 order_items.product_id -> products.distribution_center_id -> distribution_centers.name 关联。
- 当前周 W45、上周 W44、当前周之前八个完整周 W37-W44 均沿用现有日历。基线为八个周均值的算术平均，不是把八周 shipped items 合并后的平均；并检查八周有效覆盖。
- 总体 headline 只从总体视图绑定；配送中心明细的总天数和已发货件数在三个时段均对齐总体。配送中心由实际 rate/mix effects 确定候选，模型自行选择标签及名称，不硬编码答案。
- 补查路由识别缺少总体或配送中心证据的情况，允许工具调用；证据充分的文本或结构化修订不触发补查。报告复用代码事实句及单位表，模型原文与判断继续保留。
- 95 项离线测试通过，覆盖小数天数、item 而非 order 时间戳、同订单多 item、未发货项、边界日期、多国全站范围、周均值与池化均值差异、补查路由、错误中心/范围/数量/基线覆盖和报告审计。

## 唯一一次实际运行

| 项目 | 结果 |
| --- | --- |
| 实际状态 | completed，checks=[] |
| gold | 9/9，acceptance_passed=true |
| 独立报告一致性 | passed，errors=[] |
| 完整验收 | 通过；求解和批跑入口均退出 0 |
| 工具 / 模型调用 | 3 / 5 |
| 输入 token | 51,924 |
| 输出 token | 1,605 |
| 总 token | 53,529 |
| Agent 耗时 | 18.05 秒 |
| 单例进程耗时 | 32.64 秒 |
| 批跑耗时（含评分） | 32.82 秒 |
| HTTP 500 / 超时 / SQL 错误 | 本次均无 |
| 请求日志 | 5 次首尾匹配，request ID 和耗时完整，token 对齐 |
| 实际同 Agent 反馈修订 | 1 次，保留原上限 2 次；完整执行仅 1 次 |

课程模型、low、600 秒总时限、120 秒请求超时、15 次工具限制和错误日志不变；manifest 代码哈希与验收时一致。使用上一轮已通过 23 项完整性检查的同一 snap31.duckdb，文件哈希未改变。

## 查询与模型判断

总体本周 1.819956626 天，上周 1.501528588 天，八周均值 1.500640468 天，与 gold 相符。

模型最终自行返回 `fulfillment_delay_dc / distribution_center / Houston TX`。该中心本周 4.500415768 天，上周 1.492858896 天，八周均值 1.500725456 天；本周已发货 items 数 335。这些名称与数字均来自实际查询，不来自求解器读取 gold。

执行顺序为 get_schema、get_shipping_times(overall)、get_shipping_times(distribution_center)，三次均成功。两个视图都在首个草稿前取得，因此新增缺失查询路由本次未需要触发，已通过离线测试。

首个模型草稿的中心名称正确，但 root_cause_type 错用 channel_traffic_spike。代码反馈指出配送中心自身发货时长增加主导其 mix effect，模型在一次禁用工具的修订中自行改为 fulfillment_delay_dc；结构化判断没有被代码覆盖。无需额外 SQL 或 session 查询。

实际发布结论：

> Houston TX's own average shipping time was above its eight-week baseline.

原始模型结论仍保存在 result.json 的 prediction/model_prediction/final_text 及 events.json；报告呈现结论单独保存在 report_prose。事实表中 avg_ship_days 的单位为 days，shipped_items 的单位为 count，报告独立验收通过。

本次是一例训练用例验收，不代表未见测试集表现或稳定性估计。代码、测试与运行验收记录尚未 commit。
