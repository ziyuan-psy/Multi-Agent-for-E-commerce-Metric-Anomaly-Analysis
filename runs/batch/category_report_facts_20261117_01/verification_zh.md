# C26 品类收入报告事实句：一次实际运行验收

基于 `174235321772e60257dcad9446eed05db8c81433` 的未提交修改。唯一完整运行目录为 `C26/`；本次没有完整重跑，没有运行后修复代码或改写模型的结构化判断。此前失败记录均保留原样。

## 本次最小修改

仅在 reporting.py 的既有 report_view 中补上 revenue/category 呈现分支：读取所选品类的 get_category_revenue 查询，用具体品类名称描述其收入、非取消件数及单件售价相对八周基线的方向。关键数值与单位继续由既有事实表提供，不加入额外查询。

不改 metric、anomaly_exists、root_cause_type、main_driver 或 hypothesis_check。原始模型结论继续保存在 result.json 的 prediction/model_prediction/final_text 及 events.json，最终发布结论单独保存在 report_prose。缺少对应查询时不生成事实句；错误品类仍由结构化证据校验拦截。

运行文件哈希对照上一次 manifest，除 reporting.py 外均相同；单元测试新增了原文保留、结构化判断不变、错误品类不被呈现掩盖、缺少证据及报告篡改检查。91 项离线测试通过。

## 唯一一次实际运行

| 项目 | 结果 |
| --- | --- |
| 实际状态 | completed，checks=[] |
| gold | 9/9，既有评分入口 acceptance_passed=true |
| 独立报告一致性 | passed，errors=[] |
| 完整验收 | 通过；求解进程和批跑入口退出 0 |
| 工具 / 模型调用 | 5 / 8 |
| 输入 token | 108,952 |
| 输出 token | 2,345 |
| 总 token | 111,297 |
| Agent 耗时 | 34.33 秒 |
| 单例进程耗时 | 46.93 秒 |
| 批跑耗时（含评分） | 47.21 秒 |
| HTTP 500 / 超时 / SQL 错误 | 本次均无 |
| 请求日志 | 8 次首尾匹配，request ID 和耗时完整，token 与结果一致 |
| 实际同 Agent 反馈修订 | 2 次，保留原上限；完整执行仅 1 次 |

课程模型、low、600 秒总时限、120 秒请求超时、15 次工具限制和错误日志不变。manifest 中运行代码哈希与验收时一致。gold 只由既有评分器在求解进程结束后读取。

## 实际判断、范围和报告

模型最终自行选择 `price_drop / category / Outerwear & Coats`；程序没有覆盖该结构化判断。本次实际反馈中也触发了已有品类反证分支，并由模型修订答案。

get_revenue、get_revenue_decomposition、get_category_revenue 均固定 Men，国家不限。全站 get_sessions 参数为 []，成功返回五个来源 × 九周的 45 行，仅作背景证据。所有 SQL 成功，无空结果。

实际发布结论：

> Outerwear & Coats's revenue was below its eight-week baseline. Outerwear & Coats's non-cancelled unit count remained near its eight-week baseline. Outerwear & Coats's average unit price was below its eight-week baseline.

模型原始结论仍保留供审计：

> The Men revenue decline appears connected to a price drop in the category Outerwear & Coats, which contributed to the overall shortfall even as other signals showed softer demand. This suggests a basket-size/price mechanism within the category rather than a pure traffic loss.

上述两段分别保存在 report_prose 与原始预测字段中，已核对均未相互覆盖。发布说明不含泛化排名措辞，具体数值及 money/count 单位来自查询事实表，独立报告检查通过。

这是一次训练用例验收，不代表未见测试集表现或稳定性估计。代码及全部 C26 记录尚未 commit。
