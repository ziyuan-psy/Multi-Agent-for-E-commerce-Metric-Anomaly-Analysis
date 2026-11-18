# C07 收入渠道报告事实句验收

在当前分支基于 commit 2134bf5 的工作区代码上完整执行 C07 一次，没有自动重跑或实跑后的代码修复。相较上一批，执行源码仅 reporting.py 改变；模型、时限、工具、评分及日志设置不变。

## 最小修改

收入渠道结论由代码根据 main_driver 指定的 traffic_source 成员及其收入、session 查询生成。已支持的命名渠道假设证据，按原假设所指渠道的自身收入、session 和转化率生成。两部分分别使用各自渠道。
仅修改报告展示副本的 conclusion 和 hypothesis_check.evidence；原始模型文本、hypothesis、verdict、root_cause_type、main_driver 和其他结构化字段不改。缺少查询、错误主因和错误 verdict 仍由原有校验拒绝。

## 实际结果

- 实际状态：**failed_checks**。
- Gold：**8/9**，唯一错误为 root_cause_type：模型 channel_traffic_drop，gold channel_traffic_spike。
- 报告一致性：**通过**；这是展示事实与查询的一致性，不等于结构化归因正确或完整验收通过。
- main_driver=traffic_source / Email，Google 搜索流量增长假设 verdict=rejected。
- 工具调用 **2** 次，模型请求 **5** 次。
- 输入 **49,362** token，输出 **3,672** token，总计 **53,034** token。
- Agent 耗时 **43.02 秒**；含启动与评分的整批耗时 **72.59 秒**。

模型三轮 cause 依次为 no_anomaly、mix_shift、channel_traffic_drop，均被相应运行校验拦截。原有两次反馈修订均为 NONE，没有新增查询或额外修订，最终保留 failed_checks。代码没有把错误 cause 自动改为 spike。

## 保存的报告事实句

Email's revenue was above its eight-week baseline. Email's session volume was above its eight-week baseline. Email's own conversion rate remained near its eight-week baseline.

Search's revenue remained near its eight-week baseline. Search's session volume remained near its eight-week baseline. Search's own conversion rate remained near its eight-week baseline.

原始模型仍含排名/贡献措辞，已保留在 model_prediction、prediction、final_text、events.json 和 model_prose_checks。生成的事实句不使用该原始措辞；本次实际覆盖了这一展示保护。
报告副本的结构化字段与原始 prediction 一致；prediction 仅比模型原始 JSON 多出既有的三个代码绑定总体数值字段。

## 验证与限制

78 项离线测试通过（77.342 秒，无模型调用），覆盖事实句分离、原始字段保留、错误主因/判定仍被拦截、缺失证据及发布文本篡改。上一轮失败的 C07 保存结果也通过只读离线展示检查，没有改写旧记录。
保留课程模型、reasoning_effort=low、600 秒总时限、120 秒请求时限、请求重试 0、15 次工具上限和原有错误日志。
5 个模型请求均有对应开始/结束记录与请求 ID，全部为正常响应。token 用量与请求日志一致；没有 HTTP 错误、超时、取消或 SQL/工具错误。
源码哈希与运行 manifest 一致，上一批原始运行记录哈希未变。summary.json / summary.md 保留批跑脚本原始结果；verification.json 保存逐项核对、请求耗时及原始文件哈希。
本次报告一致性通过只说明已实现的事实与展示检查通过；C07 整体验收未通过，也不构成多次稳定性证明。
