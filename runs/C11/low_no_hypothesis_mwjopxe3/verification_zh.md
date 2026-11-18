# C11 无用户假设处理与 gold 空值兼容验收

本次完整实跑的原始状态为 completed，checks=[]，gold 9/9，acceptance_passed=true。没有用离线重验替代新的实际运行，也没有修改原始模型输出。

本次只修改两处行为：
- Agent 提示和 schema 描述明确：只有原问题明确提出候选原因时才检验该假设；一般“为什么变化”不构成假设。无假设时返回空 hypothesis、空 evidence 和 verdict=not_applicable。
- 离线评分器将显式 gold hypothesis_check=null 视为无用户假设，只接受空假设文本配合 not_applicable。supported/rejected、编造的假设文本和空 verdict 都不会因此得分。评分保留 actual=not_applicable、gold=null 及 comparison_note。

34 项离线测试通过，包括 null 兼容、错误输出不能得分、有明确假设时仍需匹配原 verdict。没有增加识别器、模型调用或第二个 Agent；运行时未读取 gold 或隐藏注入标签。

| 指标 | 本次实跑 |
| --- | ---: |
| 原始状态 | completed |
| 运行检查 | [] |
| Gold | 9/9 |
| 工具调用 | 4/15 |
| 模型请求 | 6 |
| 输入 tokens | 55,373 |
| 输出 tokens | 3,717 |
| 总 tokens | 59,090 |
| 耗时 | 34.90 秒 |
| SQL 错误 | 0 |
| HTTP 错误、超时 | 未观测到 |

本次有一次同 Agent 的既有反馈修订：首个草稿把加性收入的根因写为 mix_shift，原校验器拒绝；Agent 再查询一次 session 后改成 channel_traffic_drop，并完成验收。四次工具调用及全部六次模型请求均包含在上述统计内。

最终原始 model_prediction 与系统 prediction 的 hypothesis_check 完全相同：hypothesis=""，evidence=""，verdict="not_applicable"。该结论来自模型输出，并非评分器回填。

三个总体值与 Q2、渠道加总和报告一致：current=31,027.98；comparison=42,195.44；baseline=41,619.68625。主因为 Search，根因 channel_traffic_drop。

low、600 秒总时限、单请求 120 秒、15 次工具上限、错误日志及其余设置不变。请求日志 usage 加总与 result.json 一致，源码哈希与运行前 provenance.json 一致。上一次 completed 但 8/9 的全部运行文件保持原样。

本次是单次实跑的九项结构化 gold 验收，不代表稳定性或完整报告措辞评分。完整原始输出见 result.json，逐项结果见 gold_check.json，哈希与日志核对见 verification.json。
