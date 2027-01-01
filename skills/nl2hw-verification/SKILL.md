---
name: nl2hw-verification
description: 用于设计独立夹具和可执行判据，检查刺激、时间窗口、数值精度、误判与逐项评分。
---

# 12｜试验设计与独立验收

**[R1 整机必查](../nl2hardware-builder/references/realism.md)**　先预审 R1 档案，再独立重建。逐项冻结固件输出、断驱动、断传感、改环境，有运动机构再断传动，均做基线、单点干预、恢复。证据不全不进入整机评分。

**从这里开始**：[整机适配与联合仿真](../nl2hw-integration/SKILL.md) 的自动绑定记录和同步闭环轨迹。已有等价输入可直接使用；缺失时标明影响与假设，不自动扩大范围。仅使用当前角色获准的数据。

同时核对 [S 的指标溯源与试验矩阵](../nl2hw-standards/SKILL.md)，检查实际刺激、单位、误差及阈值依据与预登记一致。演示流程须另做随机输入与故障对照，演示成功不替代验收。

## 工作方法

1. 开测前登记需求 ID、工况角色、必测组合、前置、触发、实际刺激测点、单位、精度、区间开闭、持续时长、容差来源、分值与硬门槛。在概念期先完成试验设计；正式签发才要求集成证据。公开烟测正常和异常各一，私有判据不得新增未公开的要求。
2. 独立从日志和工程重算。先校验场景与依赖，再验证刺激确实到达、窗口完整、有效采样间隔、截断可信前缀、触发先后和恢复方向。检查阈值两侧及等号，缺组合、重复运行、预览、空证据、时间漂移、数值不收敛均不得误签通过。
3. 区分 PASS、DESIGN_FAIL、INFRA_ERROR、INCONCLUSIVE、UNTESTED。保存 tests、mutations、links、checks、reports/verification.json 的适用证据，区分设计错误与夹具错误。按选定协议另报得分、已知损失、未决、有效工况率、故障检出、误杀、预算和首个失败。

## 验证与交接

基线通过后逐项使刺激缺失、方向反转、时窗错移、环境失败；保留原输出不变，只破坏试验前提应判试验无效而非产品失败。步长或网格加密使结论翻转时保持未决。

交付 **冻结试验清单、裁判和回归结果**。附版本、输入摘要、复跑方法、观察值、未决项和受影响接口。局部工作只声明本阶段证据；需要继续时按[流程图](../nl2hardware-builder/references/flow.json)找直接下游。基准作者按需核对：[validity](../nl2hardware-builder/references/validity.md) · [acceptance](../nl2hardware-builder/references/acceptance.md) · [closure](../nl2hardware-builder/references/closure.md) · [contract](../nl2hardware-builder/references/contract.md)。


项目采用 NL2Product D1 时读[计分与准入边界](../nl2hardware-builder/references/scoring.md)。
