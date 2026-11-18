# Train/test 入口选择：离线验收

基于提交 `c39bd5a`；其 Agent 算法与十二例冻结回归使用的 `dd465c7` 相同。此阶段只修改入口选择和划分元数据；本次提交与最小固定 SQL playbook、离线测试及 train 验收记录一并归档。

- `single_agent.py`、`scripts/run_batch.py`、`scripts/evaluate_case.py` 均支持 `--split train|test`，默认 `train`；函数调用也默认 train。
- Agent 只读取所选划分的公开问题。批跑将 split 传给求解子进程和离线评分器；result、manifest、batch_case 和 summary 保存所选划分。
- 批跑省略 `--cases` 时，train 保留原来的八例默认列表；显式选择 test 时按公开列表选择全部 test 用例。指定 case 时拒绝跨划分或重复 case。
- 评分器按所选划分寻找 gold；无 split 字段的旧训练记录按 train 兼容。记录 split 不匹配时在读取 gold 前拒绝。

## 离线检查

完整离线单元测试 **112/112 通过**，包括 8 项新增测试。train/test 路由使用合成问题、合成 gold、模拟子进程与模拟评分，未启动真实 Agent。六项 CLI 检查通过：三个入口的 help 均显示 split 选项，三个入口均在执行前拒绝非法 split。

静态 AST 对照确认 INSTRUCTION、现有辅助函数和调查流程保持不变（仅排除入口选择与 split 元数据）；工具、归因与报告逻辑、请求日志、九字段评分器、独立报告检查、指标字典和日历文件与提交一致。low、600 秒总时限、请求超时、15 次工具上限及同次运行内反馈修订均未调整。

检查进程拦截真实仓库的 gold/test 目录及隐藏测试定义读取，并禁止外部网络连接。最终审计：真实 test 文件读取尝试 0，外部网络连接尝试 0。Windows asyncio 创建的 9 次本地 socketpair 连接单独允许；未调用课程模型或正式运行 test 集，也未重新运行训练 case。

首轮检查脚本误拦截 Windows asyncio 必需的本地回环 socketpair，导致 9 个子项失败。只修正了检查脚本的拦截范围，未因此修改 Agent 代码；第二轮完整测试通过。原始检查日志全部保留：

- `split_selection_20261118_01_tests.log`：首轮检查与静态冻结对照。
- `split_selection_20261118_01_tests_v2.log`：最终 112 项通过及访问审计。
- `split_selection_20261118_01_cli.log`：三个入口的六项离线参数检查。

本次没有读取真实 test gold，没有正式 test 成绩；这些检查只验收入口与兼容性。
