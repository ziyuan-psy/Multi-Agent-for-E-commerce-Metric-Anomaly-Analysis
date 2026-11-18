# C07 / C11 单 Agent 跨 case 验收

本次仅新增通用离线评分入口 scripts/evaluate_case.py 及四项对应测试，复用既有九字段评分。Agent、SQL 工具、报告代码、low、600 秒总时限、错误日志及全部预算均保持原样；已逐文件校验源码哈希。26 项离线测试通过。

从 packed 恢复 snapshot_07、snapshot_11，并分别通过现有 load_snapshot.py 装载 snap07.duckdb、snap11.duckdb。两库均含七张表。每个 case 完整实跑一次，未择优重跑；原始状态、失败和日志保留。

## 实跑结果

| Case | 原始状态 | Gold | 工具调用 | 模型请求 | 输入 token | 输出 token | 总 token | 耗时 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| C07 | completed | 9/9 | 3 | 4 | 30,068 | 2,184 | 32,252 | 21.04 秒 |
| C11 | failed_checks | N/A | 4 | 7 | 62,409 | 4,938 | 67,347 | 57.23 秒 |

两例合计 99,599 已报告 token，工具 7 次、模型请求 11 次；Agent 累计耗时 78.27 秒。两个 case 均未出现 HTTP 500、其他 HTTP 错误或超时，所有请求返回 usage。

## C07

原始 completed、checks=[]，gold 九项全部匹配。主因选择 Email，拒绝 Google 搜索流量增长导致收入上涨的假设。数值为美国总体 revenue：本周 46074.17，上周 42195.44，八周均值 41619.68625。

## C11

原始 failed_checks；最终 prediction=null。因此系统 gold 分数为 N/A，不计为 0/9，也不使用 model_prediction 的部分字段冒充完整答案。

Q2 SQL 已成功返回 current_revenue=31027.98、comparison_revenue=42195.44、baseline_8p_mean=41619.68625。但绑定器只接受 current_value、comparison_value、baseline_8p_mean 同时存在的总体结果。Q4 又只返回各渠道结果，没有补回总体列；在两次既有修订机会用完后仍未绑定成功。三次 SQL（包含固定 session 工具）均执行成功，失败发生在总体字段绑定阶段。

原始错误：Query overall current_value, comparison_value and baseline_8p_mean before explaining the result. 本次没有修改绑定器、放宽校验或离线改写 prediction；该问题保留为后续通用性修复项。

## 使用通用评分入口

~~~powershell
.\.venv\Scripts\python.exe -X utf8 scripts/evaluate_case.py --case-id C07 --run runs/C07/case_eval_mwjms14b
.\.venv\Scripts\python.exe -X utf8 scripts/evaluate_case.py --case-id C11 --run runs/C11/case_eval_mwjms14b
~~~

--case 也可作为 --case-id 的别名。评分先核对 case_id、snapshot_id、question，再读取所选 train case 的 gold，防止错用 C06 或其他 case 的答案。无有效系统预测时 gold_fields_passed=null；只有原始 completed、九项 gold 通过且当前检查为空时 acceptance_passed=true。

新入口输出 gold_check.json、evaluation.md。旧 compare_c06_effort.py 保留，继续支持历史 low/high 对比；新入口不再依赖固定 C06 gold。

## 原始记录

- [C07 原始结果](../../../runs/C07/case_eval_mwjms14b/result.json)
- [C07 gold 核对](../../../runs/C07/case_eval_mwjms14b/evaluation.md)
- [C11 原始结果](../../../runs/C11/case_eval_mwjms14b/result.json)
- [C11 gold 核对](../../../runs/C11/case_eval_mwjms14b/evaluation.md)

各运行目录同时保留 queries.json、events.json、requests.jsonl、report.md、report_facts.json、provenance.json 和 verification.json。

Gold 在每次模型运行结束后由离线评分器读取，未传给求解 Agent；没有读取 held-out gold。两例不足以估计整体准确率或稳定性。
