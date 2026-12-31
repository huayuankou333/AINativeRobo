# NL2Product｜评分与准入

基准作者沿用仓库中的 `protocol/v0.1/authoring.md`、`scoring/README.md` 和 `ID-01/README.md`。测试开始前先锁权重、测点、阈值、刺激与工况角色。每轮测试后用产品专属验证器生成逐项证据，再调用 `scoring/bench_score.py` 的 `aggregate(items, cases, gates, planned, controls)`。普通产品任务不凭空引入基准分值。

- 六维 R10、C15、P15、W10、I20、F30。C 分结构 8 与工业设计 7，按 ID-01 进行独立三人评审。门槛为总分至少 80，各维度至少 60%，工业设计至少 5 分且满足其余独立条件，必过项全部通过。已知硬失败不能被高总分抵消。
- 试验状态与评分表分层：`DESIGN_FAIL` 仅在有效刺激下归为对应的 FAIL；`INFRA_ERROR` 为工况 ERROR；`INCONCLUSIVE` 或 `UNTESTED` 按原因落到待验、未激发、阻断或明确缺交，不能机械统一记零。负对照单列。
- 报告初步得分、已知失分和未决，合计 100，不能重归一化；另列 PASS/(PASS+FAIL) 有效工况率、负对照检出、独立提交和独立盲测各自分母。零分母 NA。留 `report.json`、`items.csv`、`cases.csv`、轨迹、摘要、首个失败和复跑入口。
- 准入仍需独立审查 D01–D07、V01–V07、ID-01、实际 Harbor 交接及 C01–C12。通用脚本检查不替代签核。未获盲测授权时只提供缺口清单。
