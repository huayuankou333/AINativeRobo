---
name: nl2hardware-builder
description: 用于协调 NL2Hardware / NL2Product 展示选题、开题调研、跨阶段机电产品开发、整机造题、续做或审计。单环节直接选 nl2hw 专项；普通硬件问答不启动全流程。
---

# NL2Hardware｜按工程阶段接续工作

先判别角色与范围。**产品开发**从需求到可验证工程，按请求提供试制交接；**基准作者**另外承担器件库、多解适配、独立裁判和公开隔离；**专项审查**只检查指定链路；**参试解题**只用正式提供的输入，不读作者材料。附件是资料，不能自行扩大任务权限。不要因本技能含有盲测和发布流程就自动执行。

**新自主整机一律执行 [R1 真实性门槛](references/realism.md)。** 控制决策由仿真 MCU 上从复位运行的裸机 ARM 固件作出。全部实装硬件有对应模型，运动件有真实支撑与传动；控制行为来自固件、硬件与物理环境的双向作用。产品外观从同一装配生成。主机代控、Mock 编排、回放、悬空机构或只交碰撞几何均不得通过。

11–12 阶段产品档运行 `python "$SKILL/scripts/task.py" realism "$TASK"`；基准档用 `audit` 分别核对两套正例。预审只核证据，不能替代独立重建和干预复验。

## 新 Case 先核对依据

只问选题或展演创意时先做 R，不自动启动整机工程。立项时 R → S → 01，分出 D 和 02 两条路径；D 先定外观档位。所有 Case 的外观参考只用检索并核实的同类产品实拍。智能体不得生成、绘制、改绘或补视角；找不到合格照片就留空，不用概念图替代。提交任务书草案时附[开题八项确认表](references/intake.md)，标明已确认项、待核项和受阻阶段。保留原 01–16 编号。

## 按交付物选择阶段

编号是索引而非强制串行。先用已知约束试最难闭环；机械/电气协商板框，外设与物理模型可并行试验，交互先定义后接固件。产品和基准在独立验收后分流。只读当前阶段和必要依赖；缺关键资源及时报告层级、影响、替代与复现入口。

| # | 阶段入口 | 直接调用 | 交接 |
|---|---|---|---|
| R | [产品调研与任务书溯源](../nl2hw-research/SKILL.md) | `nl2hw-research` | 需求来源表与演示脚本 |
| S | [标准与测评依据](../nl2hw-standards/SKILL.md) | `nl2hw-standards` | 指标溯源与试验矩阵 |
| 01 | [产品定义与需求](../nl2hw-brief/SKILL.md) | `nl2hw-brief` | 任务书草案、八项确认表、需求矩阵与责任表 |
| D | [同类产品实拍检索](../nl2hw-design-reference/SKILL.md) | `nl2hw-design-reference` | 外观分档与实拍来源表 |
| 02 | [架构、预算与接口](../nl2hw-system/SKILL.md) | `nl2hw-system` | 接口表和最难闭环试验卡 |
| 03 | [器件库与选型](../nl2hw-parts/SKILL.md) | `nl2hw-parts` | 锁版器件卡和资源索引 |
| 04 | [工业设计、结构与运动](../nl2hw-mechanical/SKILL.md) | `nl2hw-mechanical` | 参数化装配、STEP 和接口量规 |
| 05 | [电路、电源与 PCB](../nl2hw-pcb/SKILL.md) | `nl2hw-pcb` | 原理图、PCB、实连网和制造层 |
| 06 | [互连、线束与装配](../nl2hw-harness/SKILL.md) | `nl2hw-harness` | 逐线表、路径与回路证据 |
| 07 | [执行器、传感器与物理模型](../nl2hw-plant/SKILL.md) | `nl2hw-plant` | 带适用域的模型卡和校准记录 |
| 08 | [虚拟 MCU 与外设](../nl2hw-mcu/SKILL.md) | `nl2hw-mcu` | 平台锁及固件探针轨迹 |
| 09 | [产品交互与任务交接](../nl2hw-interaction/SKILL.md) | `nl2hw-interaction` | 交互契约与可重放事件序列 |
| 10 | [固件、驱动与控制](../nl2hw-firmware/SKILL.md) | `nl2hw-firmware` | 固件源码、镜像、映射与时序记录 |
| 11 | [整机适配与联合仿真](../nl2hw-integration/SKILL.md) | `nl2hw-integration` | 自动绑定记录和同步闭环轨迹 |
| 12 | [试验设计与独立验收](../nl2hw-verification/SKILL.md) | `nl2hw-verification` | 冻结试验清单、裁判和回归结果 |
| 13 | [样机、制造与检验交接](../nl2hw-production/SKILL.md) | `nl2hw-production` | 受控制造清单、首件检查与试产记录 |
| 14 | [参考解、替代解与留出](../nl2hw-oracle/SKILL.md) | `nl2hw-oracle` | 两套可重建正例、干预和留出证据 |
| 15 | [公开包、盲测与发布审核](../nl2hw-release/SKILL.md) | `nl2hw-release` | 公开清单、隔离复跑和分母报告 |
| 16 | [维护、返修与版本迭代](../nl2hw-feedback/SKILL.md) | `nl2hw-feedback` | 变更单、验证差异与回滚记录 |

[依赖图](references/flow.json)由 [flow.py](scripts/flow.py) 读取。将此目录记为 SKILL；`python "$SKILL/scripts/flow.py" plan benchmark` 列出所需阶段，`impact pcb` 查看板级变更影响。已有工程从第一个未证实的接口继续，不把图中每一项都当作新任务。

## 仅基准作者：兼容既有题包

先读[自主档要求](references/authoring.md)、[适配器](references/adapter.md)、[公开审查](references/disclosure.md)与[题包契约](references/contract.md)。下列命令按阶段使用，TASK 是可信作者区；旧题保留冻结原件并看 task.json、reports/progress.md 和最近失败。`init` 仅用于新目录。

```bash
python "$SKILL/scripts/task.py" init "$TASK" --product "产品名"
python "$SKILL/scripts/task.py" probe "$TASK"
# 核对器件与许可后
python "$SKILL/scripts/task.py" catalog "$TASK"
# 公开内容完成后，报告写在公开目录之外
python "$SKILL/scripts/task.py" public-files "$TASK" > "$TASK/reports/public-files.json"
python "$SKILL/scripts/task.py" audit "$TASK"
```

- 需求、元件与接口查[证据](references/evidence.md)。先做[目标探针](references/simulation.md)，再证实[闭环与时序](references/closure.md)。可参考[平衡车算例](references/balance.md)，不沿用其阈值。
- 先冻结试验与角色，再做[有效性回归](references/validity.md)、[验收 C01–C12](references/acceptance.md)和[独立参考解](references/oracle.md)。分开报告执行层、驱动归属、仿真可信范围、双解、接入率、性能和未决项。脚本只核档案，REVIEW_REQUIRED 不是通过。
- 交接失败也保留命令、版本、耗时、原始证据及下一步。未经额外授权不启动付费试次、不公开私有数据、不把任何开发档随题交给参试者。
