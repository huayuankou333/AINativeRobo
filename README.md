# AINativeRobo · NL2Hardware

**给 Agent 一份产品需求，它能否设计出一台装得起来、接得通、用户会操作、出故障后还能恢复的产品？**

AINativeRobo 研究从自然语言需求到可交互机电产品的设计与评测。我们把一台产品作为一道题，让结构、电路、线束、固件和交互在同一套物理约束下工作。渲染图、单项编译成功或一次操作演示，都不能单独证明整机可用。

## 从哪里开始

| 分支 | 用途 | 入口 |
| --- | --- | --- |
| `main` | 项目介绍与导航 | 当前页面 |
| [`showcase`](https://github.com/huayuankou333/AINativeRobo/tree/showcase#readme) | NL2Product 产品案例库 · 8 个领域，13 个案例 | [按领域浏览](https://github.com/huayuankou333/AINativeRobo/tree/showcase#readme) · [下载交互网页](https://github.com/huayuankou333/AINativeRobo/raw/refs/heads/showcase/gallery/NL2Product-Cases.html) |
| [`task-admission`](https://github.com/huayuankou333/AINativeRobo/tree/task-admission) | 出题和审核：哪些题可以进入正式盲测 | [准入细则](https://github.com/huayuankou333/AINativeRobo/blob/task-admission/admission.md) · [工业设计要求](https://github.com/huayuankou333/AINativeRobo/tree/task-admission/ID-01) |
| [`tasks`](https://github.com/huayuankou333/AINativeRobo/tree/tasks) | 开发中的题目、参考实现和验证记录 | [T03.03 · 双人共享便携蓝牙音箱](https://github.com/huayuankou333/AINativeRobo/tree/tasks/tasks/T03.03-echo) |

## 什么算做出了一台产品

1. **能重建。** 从提交的可编辑 CAD、原理图与 PCB、逐线表、固件和物料清单出发，独立重建工程。明确哪些由题目提供，哪些由 Agent 设计。
2. **能联动。** 沿同一条信号链检查操作、控制、电路和负载。例如按下播放键后，不只检查界面是否显示「播放」，还要看扬声器是否真的有电流，以及电池压降能否触发保护。
3. **能验收。** 按产品定义正常、边界、异常恢复和重复使用场景，报告工程重建、CAD、PCB、线束、产品交互与整机功能六维证据。未验证项单列，仿真结论不代替实物实测。

## 当前进度

仓库处于开发验证阶段。首个收录案例 **T03.03** 在固定主板、外壳和线束上验证双手机交接、播放控制与故障恢复。它是交互与整机联调专项，不是从零完成的整机盲测题。题目是否符合准入条件，与某份实现是否通过验收，是两个不同的结论。

开发内容请提交到对应分支，`main` 只维护这份介绍。开展盲测时仅交付该题声明的 Agent 输入，不能把整个仓库交给参试者。
