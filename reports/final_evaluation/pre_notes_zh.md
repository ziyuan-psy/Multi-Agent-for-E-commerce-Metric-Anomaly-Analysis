# Pre 讲稿：内容诊断与端到端交付分开呈现

## 评测口径

系统冻结于 7f30efe，三种方法 × 17 个 holdout cases 各一次，原始执行未变。在复盘初次端到端评测结果后，对同一批输出补充分项内容评分；这不是新的独立 holdout 实验。

内容评分逐项衡量异常标志、原因、driver、KPI 和明确用户假设；无用户假设时，多写假设不扣核心分。数值容差、gold 标签和 driver 定位要求未放宽。报告未通过或状态 failed_checks 不再让其他正确字段失分。

使用每个 run 保存的 prediction；缺失时使用最后保存的 model_prediction。包含未通过交付检查的草稿；不挑中间最好答案，不从 SQL 补写缺失数值。

## 主表

直接使用 [pre_results_table.md](pre_results_table.md)。两个 agent 的内容检测均为 TP=11、FP=1、FN=3、TN=2，Precision=91.7%、Recall=78.6%。原因类型正确率为 7/14 与 8/14，原因+driver 均为 6/14，三个 KPI 全对均为 9/17，明确用户假设正确为 3/5 与 4/5。

原始交付率仍为单 agent 10/17、双 agent 6/17；严格完整通过仍为两者 3/17。内容评分不能改称成功交付率，也不能把它当作一轮新的实验。固定 SQL 只有 4/17 保存了预测，三个 controls 没有输出，不能用零误报推断安全性。

## 四个重点案例

- **C25：额外内容不抹掉正确诊断。** 双 agent 的原因、driver、KPI 都对，多判一个用户未提出的假设，原来只有 8/9。新口径跳过不适用的假设项，为适用字段 8/8。
- **C39：分项得分与交付失败可以并存。** 双 agent 检测、KPI、Japan 定位正确，原因错判 mix_shift；分别计分，failed_checks 保留。Verifier 两次 pass，没有发现该机制错误。
- **C29：机制与定位分开。** 双 agent 识别 price_drop，原因得分；未找到 Outerwear & Coats 类别，driver 定位不得分。
- **C49 / C33：真实问题不会因新口径消失。** C49 错把 Belgium 当成 site-wide，两种 agent 的保存内容都为 FP；C33 错把发货耗时当成订单数，两种都为 FN。双 agent 原来被拦住的草稿现在也暴露在内容评分中。

C12 可作为补证据的辅助案例：两种 agent 的原因和 KPI 原本都对；双 agent 通过 Verifier 要求补 sessions，明确假设判断也正确。不要把它表述成单 agent 没有任何正确诊断。所有链接见 [案例分析](presentation_cases.md)。

## 可以直接讲的英文

> We separate diagnostic content from successful delivery. Using the same saved outputs, both agent systems achieved 91.7% anomaly precision and 78.6% recall. The two-agent system had slightly more correct cause-type and explicit-hypothesis judgments, while cause-plus-driver accuracy and KPI correctness were tied. These content scores include unpublished drafts. Under the implementation's initial strict acceptance checks, both systems still fully passed three of seventeen cases.

## 教授反馈与限制

异常定义仍为相对八周基线变化超过 5%，标签来自受控注入和 SQL 自检。内容口径明确报告误报和漏报，缺失预测与正常预测分开。Guardrails 与 handoff 可用原有架构/trace 说明，本次未增加演示或安全实验。

17 个 synthetic cases、3 个正常 controls、每个 case 一次，不能声称显著提升或运行稳定性。调整后的口径必须标注为对既有输出的事后内容分析；保留原口径对照，不能只呈现较好看的数字。
