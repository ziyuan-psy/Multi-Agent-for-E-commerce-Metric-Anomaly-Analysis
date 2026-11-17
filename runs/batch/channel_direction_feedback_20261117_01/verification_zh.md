# C07 渠道流量方向反馈验收

基于当前分支 commit 2134bf5 的工作区代码，完整执行 C07 一次。没有自动重跑或实跑后的代码修复；原有同一 Agent 内至多两轮校验修订保留。

## 最小修改

执行源码相较上一轮仅 single_agent.py 改变：根据所选收入主因渠道与 session_source 映射，反馈该渠道当前 session、八周基线和相对变化。超过字典阈值时，明确建议 spike 或 drop；变化接近基线、证据缺失或无正基线时不强行给出标签。
方向相反时，明确反馈替代原先一律建议查浏览器的文字。初始 no_anomaly、mix_shift 等其他错误 cause 的修订也可收到相同方向提示。代码不写入 root_cause_type，不改选定主因，由模型返回修订后的 JSON。

## 实际验收

- 实际状态：**completed**，checks=[]。
- Gold：**9/9**；报告一致性：**通过**；批跑退出码 0。
- 最终 root_cause_type=channel_traffic_spike，main_driver=traffic_source / Email。
- 用户原假设为 Did Google search traffic grow?，verdict=rejected。
- 工具调用 **3** 次，模型请求 **5** 次。
- 输入 **52,646** token，输出 **2,442** token，总计 **55,088** token。
- Agent 耗时 **28.81 秒**；含启动与评分的整批耗时 **63.43 秒**。

## 模型自行修正的证据

events.json 中首轮模型返回 mix_shift。代码反馈记录 Email 的 session 为 276，八周均值 125.25，相对增长 +120.36%，并明确建议 channel_traffic_spike。修订工具模式为 NONE，模型没有补查或更换主因，下一轮原始模型 JSON 自行返回 channel_traffic_spike。
本次使用一次既有反馈修订。final_text 解析后与 model_prediction 完全一致，其中的 cause 就是 spike；prediction 保留全部模型原始字段，仅增加既有三个代码绑定总体数值字段。报告展示副本也未改变结构化判断。
原始模型仍有贡献/排名措辞，已保留供审计；报告继续使用既有代码事实句，结论描述 Email，假设证据描述 Search，各自使用其自身基线。

## 检查与限制

80 项离线测试通过（77.761 秒，无模型调用），包括增长、下降、渠道映射、主因与假设分离、平稳/缺证据不强行分类、原始 JSON 不被修改。上一轮保存的错误 drop 在只读诊断中得到明确 spike 反馈，原始保存记录未被改写。
课程模型、low、600 秒总时限、120 秒请求时限、请求重试 0、15 次工具上限、原有错误日志及其他设置不变。数据库预检为只读打开且含 7 张表。
5 个模型请求开始/结束均对应，返回正常响应且保留请求 ID 和逐次耗时。token 汇总与日志一致，没有 HTTP 错误、超时、取消或 SQL/工具错误。
源码哈希与执行 manifest 一致，上一轮原始文件哈希未变。summary.json / summary.md 保留原始批跑汇总；verification.json 保存逐项核对、请求耗时、测试和原始文件哈希。
此结果是一例一次的实跑验收，不是多次稳定性证明，也不是无约束自然语言语义评分。
