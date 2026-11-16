# C06 high 与 low 运行对比

本次只新增运行了一次 high，沿用 15 次工具、18 次模型请求、300 秒和 120,000 已观测 token 的原有限制。模型仍为课程的 @30875-fall26-openai/gpt-5-nano。

结论：high 在 300 秒上限处停止，未完成修订。超时前草稿通过 8/9 项结构化 gold 核对；历史 low 保存结果经修正校验器后复核通过 9/9。

| 项目 | low 历史运行 | high 本次运行 |
| --- | ---: | ---: |
| 结构化 gold 字段 | 9/9 | 8/9（超时前草稿） |
| 工具执行次数 | 8/15 | 3/15 |
| 模型请求次数 | 11 | 5 |
| 输入 token | 92,089 | 22,324 |
| 输出 token | 9,468 | 39,716 |
| 总 token（已返回 usage） | 101,557 | 62,040 |
| 耗时（秒） | 67.99 | 300.09，超时 |
| SQL 成功 / 错误 | 5 / 2 | 3 / 0 |

## Gold 与证据核对

- 两次的本周收入 32,069.52、上周收入 27,319.89、八周均值 27,004.90625 均匹配 gold。
- 两次都识别到异常，主要成员为 traffic_source / Facebook，并否定用户的 Google 下降假设。
- high 的 root_cause_type 为 mix_shift，gold 为 channel_traffic_spike，这是 9 个结构化字段中的唯一不匹配项。
- high 的会话 SQL 实际查到 Facebook 上周 364 次、本周 612 次，转化率均为 25%。该证据支持流量增长，而其草稿仍错误分类为 mix_shift。
- high 的 Q2 渠道收入查询遗漏排除 Cancelled，得到 Facebook 本周收入 13,134.12；gold 正确值为 11,740.23。SQL 能执行成功不代表指标口径正确，这一问题不包含在九项顶层字段的计分里。

## 比较限制

- low 原始状态为 failed_checks，原因是旧校验器不认识 purchases / purchase_sessions 等价列名；后续对原始结果离线复核通过，原始结果未改写。它的调用和耗时包含该问题引起的额外修订。
- high 也遇到校验器别名限制：Q1 的 current_revenue / comparison_revenue 已提供正确数字，但当前别名白名单未识别，造成额外检查反馈。这两个报错不能视为数值错误。
- high 的 300.09 秒是被停止时的时间，不是完成调查所需的时间。最终在途请求可能没有返回 usage，62,040 是已返回 usage 的累计，不是完整账单。
- 两者各只有一次记录，且历史校验器版本不同；这是一组观察性比较，不足以证明 high 普遍优于或劣于 low。
- 当前代码配置继续保留 high；未自动修改配置，也未再调用模型。

原始 high 记录：[result.json](result.json)、[queries.json](queries.json)、[events.json](events.json)、[provenance.json](provenance.json)。

逐字段和统计数据：[comparison.json](comparison.json)、[comparison.md](comparison.md)。

可重复执行的离线比较命令（不调用 API）：

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/compare_c06_effort.py --high runs/C06/high_mwippzr6
```
