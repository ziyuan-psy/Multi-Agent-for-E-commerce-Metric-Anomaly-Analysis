# C41 代码生成渠道事实句：单次完整运行验收

本次只完整执行一次 C41，没有自动重跑。原始状态为 **completed**、`checks=[]`，正式 **gold 9/9**，独立报告一致性 **passed**，完整验收 true，批次退出码 0。不是对旧失败结果的离线改标。

## 最小修正与审计边界

- 转化率报告新增 `report_view` 展示副本，根据所选 session_source 对应的真实查询行生成两句事实：该渠道自身转化率相对八周基线的情况，以及 session 流量权重的变化。模型没有选择有效、已查询的来源时，不替它选择或纠正主因，原证据检查继续拒绝缺失或错误结果。
- 报告中的假设证据按查询返回的自身转化下降来源列表生成。原始 metric、anomaly_exists、root_cause_type、main_driver、hypothesis、verdict 和三个总体数值不被展示副本改写。错误原因类型、主因或 verdict 仍会失败。
- `model_prediction`、`final_text`、`events.json` 及带有原有三个总体数值绑定的 `prediction` 保留原始模型文本。`report_prose` 单独记录实际展示文字，`model_prose_checks` 记录原始文字警告。
- 运行和独立报告验收检查实际展示副本及 Markdown，而不再因未发布的原始模型措辞拒绝正确的代码报告。数字、排名和贡献段落继续由现有代码生成。其他指标的报告路径不变。

本次仅修改报告展示及其接入、增加相应离线测试；没有新增 Agent、评审模型、补查、修复或重跑循环。查询工具、批跑器、gold 评分入口、错误日志和模型设置不变。

## 本次实际结果

| 项目 | 本次 |
| --- | ---: |
| 原始状态 | completed |
| Gold | 9/9 |
| 报告一致性 | passed |
| 工具调用 | 3/15 |
| 模型请求 | 4 |
| 输入 tokens | 37,069 |
| 输出 tokens | 1,142 |
| 总 tokens | 38,211 |
| Agent 耗时 | 16.00 秒 |
| 批次墙钟耗时（含启动与评分） | 31.79 秒 |
| 原 Agent 同会话反馈修订 | 0 |

原始模型选择 `conversion_rate`、异常 true、`mix_shift / session_source=YouTube`，用户假设 rejected。三个总体值依旧由原绑定逻辑取自总体查询，全部匹配 gold。代码没有替模型修改上述判断。

实际报告的事实句为：

> YouTube's own conversion rate remained near its eight-week baseline. YouTube increased its share of sessions compared with its eight-week baseline.

报告假设证据为：

> No queried session source showed an own-conversion-rate decline beyond the anomaly threshold.

代码排名/贡献段落和 38 条数值事实仍保留，包括当前 session 流量权重 36.5311%、purchase session 占比 18.3924%、自身转化率 12.0073%，分别标明分母与单位。没有在事实句中加入角色或排名标签。

## 原始文本与判断未改写

已逐字段核对：解析 `final_text` 得到的对象与 `model_prediction` 完全一致；`prediction` 中所有原有模型字段也与 `model_prediction` 一致，唯一新增项仍为原实现的 current_period_value、comparison_period_value、baseline_8p_mean。模型原结论和 hypothesis_check.evidence 没有被覆盖。

`report_prose` 是单独的展示文字，内容与保存的查询一致，出现在 Markdown 的 Explanation 中。模型原文字可以从上述审计字段完整读取。本次原始文字自身也通过了措辞审计（model_prose_checks=[]）；不能把本次成功解读为模型从此稳定遵守命名要求。

“即使原始模型文字含角色标签，仍能生成正确报告且不改结构化判断”的确定性保障由合成数据测试及对上次原始坏文本的内存重验验证。旧失败文件、状态和评分未被改写。

## 测试与记录

完整 **70 项离线测试通过**（47.518 秒，无模型调用）。测试覆盖原始对象不被修改、结构化字段与 verdict 保持一致、代码事实正确、未发布的错误措辞保留供审计、错误原因/主因/verdict 仍失败、发布报告被替换成原始坏文本时仍失败，以及原有数字/范围/份额/身份校验。其他指标原有测试继续通过。

本次工具为 get_schema、overall conversion、session_source conversion，全部成功；4 次 API 请求全部正常返回，request ID 和用量齐全，逐请求汇总与 result、batch_case、summary 一致。没有工具/SQL 错误、HTTP 错误、超时、取消、预算停止或未知用量。

课程模型 `@30875-fall26-openai/gpt-5-nano`、low、每例 600 秒、单请求 120 秒、无重试及所有原预算保持不变。执行前后源码哈希一致，旧记录完整保留。本批记录未包含项目密钥。

`manifest.json` 保存执行代码哈希；`verification.json` 保存字段不变、展示文本、请求用量及原始产物哈希等验收证据。父进程日志为相邻的 `../code_channel_facts_20261117_01_console.log`。未提交或推送。本次为一个训练案例的一次成功运行，不是多次稳定性估计或无限范围语义评分。
