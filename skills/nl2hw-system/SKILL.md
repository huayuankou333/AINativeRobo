---
name: nl2hw-system
description: 用于分解整机架构，分配电源、时序和空间预算，冻结跨域端口契约。
---

# 02｜架构、预算与接口

**[R1 整机必查](../nl2hardware-builder/references/realism.md)**　先画能量、信号、载荷回路，指定哪一个 ARM 外设读到反馈、哪一个输出影响负载。外部只规定操作和环境，不规定设备动作结果。

**从这里开始**：[产品定义与需求](../nl2hw-brief/SKILL.md) 的需求矩阵与责任表。已有等价输入可直接使用；缺失时标明影响与假设，不自动扩大范围。仅使用当前角色获准的数据。

## 工作方法

1. 从关键结果反向追踪到输入：结果量 ← 负载 ← 功率级 ← MCU ← 传感器或操作。画出回流、电源下陷和故障反馈；每个跨域端口给稳定 ID、单位、正方向、坐标、采样时刻、持有方和超域处理。
2. 对立两个可替代架构，核算同时启动峰值、稳态、低电、重量/空间、成本和端到端延迟。为传感、计算、通信与执行分别分配余量；静态额定值不能代替动态峰值。将争议接口变成小试验，先贯通最危险的一条链。
3. 保留外部契约，分离内部实现。基准作者定义设计自由度和每题独立的 public/submission.schema.json、单位与持久引用；设计方用 submission_manifest.json 指向真实工程。禁止按参考位号或唯一拓扑匹配。

## 验证与交接

换一个合法引脚或一个组合件，检查端口是否仍可表达；只改清单不改工程应被识别为不一致。接口变更先通知责任模块，旧版结果不回写。

交付 **接口表和最难闭环试验卡**。附版本、输入摘要、复跑方法、观察值、未决项和受影响接口。局部工作只声明本阶段证据；需要继续时按[流程图](../nl2hardware-builder/references/flow.json)找直接下游。基准作者按需核对：[adapter](../nl2hardware-builder/references/adapter.md) · [contract](../nl2hardware-builder/references/contract.md) · [closure](../nl2hardware-builder/references/closure.md)。
