# C41 具体渠道名称报告修正：单次完整运行

本次只完整执行一次 C41，没有自动重跑。原始状态 **failed_checks**，结构化 **gold 9/9**，独立报告一致性 **failed**，完整验收 false，批次退出码 1。模型不再写前次的 `dominant channel`，但最后仍写 `YouTube as the main driver`，本次修改未能让它完全遵守报告命名规则。

## 最小修正范围

- 转化率任务的指令、任务锚点和 JSON 字段说明明确要求直接写查询返回的 session_source 名称，名称前后不加角色标签或排名修饰。
- 模型可见的转化率工具结果把 `dominant_member` 标签改成中性的 `driver_candidate`，避免把查询内部的归因选择标签写成报告中的排名措辞。只做顶层视图复制和标签映射，原始查询、数值及 trace 中的 dominant_member 保留，验证与代码报告仍使用原记录。
- 排名错误反馈直接给出模型选择的具体来源名，例如本次的 YouTube，要求以该名称为句子主体，删除角色/排名修饰。排名和贡献说明继续由代码生成；原排名校验没有放宽，原始模型输出也未被事后替换。

只修改 `single_agent.py`、`reporting.py` 的上述指令、模型视图及反馈，并增加相应离线测试。查询工具、评分器、批跑器、错误日志、文本修订模式 NONE、课程模型、low、600 秒及其余模型参数和预算保持不变。没有新增 Agent、模型阶段、修复循环或重跑。

## 实际状态及用量

| 项目 | 本次 | 上次 session 占比验证 |
| --- | ---: | ---: |
| 原始状态 | failed_checks | failed_checks |
| Gold | 9/9 | 9/9 |
| 报告检查 | failed | failed |
| 工具调用 | 3/15 | 3/15 |
| 模型请求 | 6 | 6 |
| 输入 tokens | 63,490 | 62,960 |
| 输出 tokens | 1,930 | 1,789 |
| 总 tokens | 65,420 | 64,749 |
| Agent 耗时 | 31.43 秒 | 48.69 秒 |
| 批次墙钟耗时 | 47.29 秒 | 62.98 秒 |

耗时为单次观测，不是多次稳定性或性能比较。

最后结构化预测为 `mix_shift / session_source=YouTube`，异常 true，用户假设 verdict=rejected，总体三个数值均匹配 gold。最后一次模型 JSON 存在，但因报告检查未通过，不能称为 completed。

## 剩余失败及修订轨迹

首轮说明含有贡献/角色表述。两次原 Agent 文本修订后，最终 conclusion 为：

> The site-wide conversion rate drop is explained by a mix shift with YouTube as the main driver, while YouTube’s own conversion rate did not worsen.

`main driver` 仍是原排名检查禁止在模型报告中生成的角色标签。因此最后唯一的错误指向 conclusion，假设说明已不再被排名检查拦截。没有放宽检查来取得通过，也没有把原始答案改成离线通过的结果。

本次仍只查询 schema、overall conversion、session_source conversion；两次修订均为 required_queries=[]、revision_tool_mode=NONE，修订后的工具调用均为 0。保存了第三条未执行的最终失败反馈，实际修订只有两次。

session 占比、分母与变化方向检查未报错；代码仍分别填充 session 权重、purchase session 占比及自身转化率，排名和贡献段落由代码根据查询生成。当前未通过的是模型结论中的角色措辞，不是数据缺失、两种占比混淆、预算停止或 HTTP 问题。

## 测试与记录保留

完整 **69 项离线测试通过**（37.112 秒，无模型调用）。新增测试验证模型可见候选标签中性化、原始元数据与查询行不变、排名措辞继续被拒绝、反馈包含实际来源名、改成具体名称后通过运行与报告检查，且代码生成的排名段落仍保留。文本命名仍依赖模型遵从指令，这次实际运行未完全成功。

6 次请求均正常返回，request ID 与用量齐全，逐请求汇总与 result、batch_case 和 summary 一致。无工具/SQL 错误、HTTP 错误、超时、取消、预算停止或未知用量。数据库通过原只读预检查，无模型或分析工具调用。

本次查询记录与上次完全一致，模型可见的中性标签不会改写内部原始记录。执行前后源码哈希相同，旧运行产物保持不变，本批记录未包含项目密钥。

`manifest.json` 保存执行源码哈希；`verification.json` 保存上述验证及原始产物哈希。父进程日志为相邻文件 `../named_channel_prose_20261117_01_console.log`。未提交或推送。本次为单个训练案例的一次执行，不是完整语义评分或稳定性估计。
