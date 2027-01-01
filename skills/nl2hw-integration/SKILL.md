---
name: nl2hw-integration
description: 用于把原生 CAD、PCB、线束、目标固件和物理模型自动绑定到同一台架并验证因果。
---

# 11｜整机适配与联合仿真

**[R1 整机必查](../nl2hardware-builder/references/realism.md)**　同一时轴前向求解：传感 → ARM 读取和输出 → 电路与执行器 → 传动及环境 → 下一次采样。禁止真值旁路、Mock 应答、按帧移动和结果回放。逐件回读 BOM、装配和模型绑定。

**从这里开始**：[互连、线束与装配](../nl2hw-harness/SKILL.md) 的逐线表、路径与回路证据、[产品交互与任务交接](../nl2hw-interaction/SKILL.md) 的交互契约与可重放事件序列、[固件、驱动与控制](../nl2hw-firmware/SKILL.md) 的固件源码、镜像、映射与时序记录。已有等价输入可直接使用；缺失时标明影响与假设，不自动扩大范围。仅使用当前角色获准的数据。

## 工作方法

1. 先做一个真实输入到负载再回到控制器的最小闭环。解析原生工程，回读几何、铜、配对、镜像，构建带单位和持久引用的装配图与网络。清单是定位索引，不是物理事实。换序、多实例、多件一功能和多功能单件按真实关系匹配。
2. 在考官侧实现 verifier/adapt SUBMISSION OUT 并由 verifier/evaluate 调用；普通产品则输出等价的可复跑联合台架。区分格式拒绝、清单与工程不符、合法但超出平台能力、接入成功后性能失败。不能按方案 ID 特判、手动重接或重写提交。
3. 定义统一时轴、采样保持、事件优先级、接触和掉电复位、快系统子步、代数环收敛规则。沿一次操作追到总线、驱动电压、电流、负载、传感与下一次反馈。测量时刻与宿主耗时分开。

## 验证与交接

在相同外部条件下做基线、单点干预、恢复。只改标签和一致改名不应改变结果；只改清单或只改工程应报告矛盾。若故障被冗余补偿，要看到中间量变化，不强求整机失控。

交付 **自动绑定记录和同步闭环轨迹**。附版本、输入摘要、复跑方法、观察值、未决项和受影响接口。局部工作只声明本阶段证据；需要继续时按[流程图](../nl2hardware-builder/references/flow.json)找直接下游。基准作者按需核对：[adapter](../nl2hardware-builder/references/adapter.md) · [contract](../nl2hardware-builder/references/contract.md) · [closure](../nl2hardware-builder/references/closure.md) · [acceptance](../nl2hardware-builder/references/acceptance.md)。
