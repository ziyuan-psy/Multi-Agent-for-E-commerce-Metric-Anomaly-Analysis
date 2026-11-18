# 原问题证据路由与假设事实句验收

基于分支 feature/single-agent-evaluation、commit 257eee1 的工作区代码完成三处最小修正，并按 C06、C21、C46 顺序各完整运行一次。单例失败后继续的批跑设置不变；本批三例均通过，没有自动重跑或实跑后的代码修复。

## 修改与校验

- 原收入问题明确提示订单数稳定时，运行与报告检查都要求现有收入分解证据；缺失查询路由不再等待模型先选 revenue_decomposition。反馈按已观察到的分解因素引导模型，不写入判断字段。
- 命名渠道解析复用字典已有 Google 别名，增加下降型假设。明确流量下降使用 session 变化，渠道收入下降使用收入变化；仍使用自身八周基线及字典阈值。
- 假设事实句独立于主因分支生成，覆盖无异常、main_driver=null。只修改展示副本的证据文字，原始模型文本和结构化判断保留。
- 课程模型、low、600 秒总时限、120 秒请求时限、0 请求重试、15 次工具上限、原有两轮反馈修订上限与错误日志不变。

## 实际结果

三例均实际 completed、checks=[]、gold 9/9、报告一致性通过；批跑退出码 0。

| Case | 实际状态 | Gold | 报告 | 工具 | 模型请求 | 输入 token | 输出 token | 总 token | Agent 秒 |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| C06 | completed | 9/9 | 通过 | 3 | 5 | 50,647 | 1,629 | 52,276 | 28.78 |
| C21 | completed | 9/9 | 通过 | 4 | 6 | 68,667 | 1,839 | 70,506 | 26.52 |
| C46 | completed | 9/9 | 通过 | 3 | 5 | 52,769 | 2,021 | 54,790 | 27.67 |

合计工具 **10** 次、模型请求 **16** 次；输入 **172,083** token、输出 **5,489** token，总计 **177,572** token。Agent 合计 **82.97 秒**；整批含启动和评分耗时 **119.15 秒**。

## 路径与审计核对

- C06：Google 下降假设解析到 Search/Adwords，展示证据使用其自身基线，收入结论仍使用 Facebook。缺少 session 时原运行要求补查，随后由模型返回正确结构化判断。原始贡献/排名措辞保留，未发布到假设事实句。
- C21：首轮已经执行 get_revenue_decomposition，返回 dominant_component=units_per_order。一轮既有文本反馈纠正了 cause 标签，最终为 aov_drop_basket_size / revenue_decomposition / units_per_order。缺失分解时的 ANY 补查分支由上一批失败记录诊断及离线测试覆盖，本轮未声称该补查分支在实跑中触发。
- C46：最终保留 anomaly_exists=false、root_cause_type=no_anomaly、main_driver=null、verdict=rejected。即使原始假设证据仍有贡献措辞，展示也使用 Facebook 自身收入、session、转化率相对基线的代码事实。
三例 final_text 解析后均与 model_prediction 一致；prediction 保留模型全部原字段，仅增加原有三个代码绑定总体数值字段。报告展示副本也没有修改 metric、anomaly、cause、driver、hypothesis 或 verdict。

## 验证与限制

83 项离线测试通过（40.831 秒，无模型调用）。保存失败结果的诊断显示：C06/C46 展示可通过，C21 错误归因仍会被拒绝并要求收入分解。诊断未执行数据库查询或改写旧记录。
16 个请求开始/结束均对应，全部返回正常响应，保留请求 ID 与逐次耗时。各例 token 与请求日志之和一致，没有 HTTP 错误、超时、取消或 SQL/工具错误。
执行源码仅 single_agent.py、reporting.py 相较上一批改变，当前哈希与运行 manifest 一致。上一批原始文件哈希未变。预检确认三个数据库均只读打开，各有 7 张表。
summary.json / summary.md 保留原始批跑汇总，verification.json 保存逐项核对、请求耗时、测试和原始文件哈希。
这只是三例各一次的验收，不表示当前代码已重新通过完整八例，也不构成稳定性或通用语义评分证明。
