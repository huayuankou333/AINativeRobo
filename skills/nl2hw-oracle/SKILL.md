---
name: nl2hw-oracle
description: 用于整机基准的参考解研发、双方案适配、负对照和独立留出，不用于普通产品交付或参试解题。
---

# 14｜参考解、替代解与留出

**[R1 整机必查](../nl2hardware-builder/references/realism.md)**　两套正例分别提供 R1 装配、逐件模型、ARM 镜像与干预记录，并在同一独立台架重建。不得共享预录输出。

**从这里开始**：[试验设计与独立验收](../nl2hw-verification/SKILL.md) 的冻结试验清单、裁判和回归结果。已有等价输入可直接使用；缺失时标明影响与假设，不自动扩大范围。仅使用当前角色获准的数据。

## 工作方法

1. 区分开发搜索与最终重建。搜索前由独立方锁整组保留场景、种子及摘要。研发侧可增加诊断但最终提交只用允许输入、统一资源和正式接口。锁次数、并发、费用与无改进停止条件；保留种子、失败分类与最佳合法候选。
2. 从源重建两套在机械和 PCB 上均实质不同的方案，各走同一适配与判分入口，按冻结预算在两个洁净环境复跑。只改名称、文件顺序或抄录离线答案都不是替代解。分别核查目标程序执行层级、关键驱动作者及实际负载。
3. 先做等价改名、空壳模板、机械/电路/跨域缺陷和恢复，再锁库、适配、阈值与镜像，在未参与适配开发的合法组合上测接入率与性能通过率。填 reports/adapter.json、reports/verification.json 的 holdout和重建日志；接入后真实设计失败不能混作误拒。

## 验证与交接

若根据留出修改方案或裁判，旧批次降为开发证据，须新建独立留出。自动适配需手工干预、缺第二解或未做独立复跑时，不签发自主整机准入。

交付 **两套可重建正例、干预和留出证据**。附版本、输入摘要、复跑方法、观察值、未决项和受影响接口。局部工作只声明本阶段证据；需要继续时按[流程图](../nl2hardware-builder/references/flow.json)找直接下游。基准作者按需核对：[oracle](../nl2hardware-builder/references/oracle.md) · [adapter](../nl2hardware-builder/references/adapter.md) · [contract](../nl2hardware-builder/references/contract.md) · [acceptance](../nl2hardware-builder/references/acceptance.md)。
