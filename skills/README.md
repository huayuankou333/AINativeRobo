# NL2Hardware Skills · 机电产品开发与基准制作

**新自主整机一律执行 [R1 真实性门槛](nl2hardware-builder/references/realism.md)。** 控制决策由仿真 MCU 上从复位运行的裸机 ARM 固件作出。全部实装硬件有对应模型，运动件有真实支撑与传动；控制行为来自固件、硬件与物理环境的双向作用。产品外观从同一装配生成。主机代控、Mock 编排、回放、悬空机构或只交碰撞几何均不得通过。

[总入口](nl2hardware-builder/SKILL.md) · [三份来源与迁移](MERGE.md) · [交接与返修示例](HANDOFF.md) · [模块依赖表](nl2hardware-builder/references/flow.json)

**一份产品需求，从哪里开始？** 只有想法时先用 `$nl2hw-research` 核对来源，再用 `$nl2hw-standards` 定测法、`$nl2hw-brief` 写任务书；已有工程时直接找负责变化的阶段。跨域或需要续做时用 `$nl2hardware-builder`。套件是研发操作说明和审查工具，不自带 CAD、仿真器、器件库或可直接通过的整机。

**新增 R / S / D**：原 01–16 编号不变。新 Case 先填[开题证据表](nl2hardware-builder/references/intake.md)。所有 Case 的外观参考只用检索并核实的同类产品实拍。智能体不得生成、绘制、改绘或补视角；找不到合格照片就留空，不用概念图替代。D 负责查证，A/C 只登记边界。已审材料可用 `--available` 复用，保留来源版本。

## 流程图

![产品开发与基准交付的 19 个阶段](workflow.png)

<details>
<summary>展开精确的交接依赖图</summary>

```mermaid
flowchart TD
 R[R 产品调研] --> S[S 标准与测评]
 R --> A[01 产品定义]
 S --> A
 A --> DR[D 同类产品实拍检索]
 DR --> D
 S --> L
 A --> B[02 系统架构与接口]
 B --> C[03 器件库与选型]
 B --> U[09 交互与任务交接]
 C --> D[04 工业设计与机械]
 C --> E[05 电路与 PCB]
 C --> G[07 负载与传感模型]
 C --> H[08 虚拟 MCU]
 D --> F[06 互连与线束]
 E --> F
 E --> J[10 固件与控制]
 G --> J
 H --> J
 U --> J
 U --> K[11 整机适配与联仿]
 F --> K
 J --> K
 K --> L[12 独立验收]
 L --> M[13 样机与制造交接]
 M --> P[16 维护与返修]
 L --> N[14 双参考解与留出]
 N --> O[15 公开包与发布审核]
 O -. 基准版本问题 .-> P
 P -. 新修订 .-> B
```

</details>

**箭头是交接依赖，不是排期。** 先冻结可用输入和测法，尽早试最困难的物理链。机械和 PCB 要先共享孔位、端口与板框；固件可先用探针验证，正式证据必须再绑定真实工程。图中实线是必需输入，虚线是跨版本反馈，脚本只遍历实线。产品线不要求双参考解；基准线不要求真实生产。无独立线束须说明适用性；无 MCU 只能按非 R1 专项交接。

## 选择一个阶段

| # | 方法与交接 | 调用名 | 输入阶段 | 本阶段交付 |
|---|---|---|---|---|
| R | [产品调研与任务书溯源](nl2hw-research/SKILL.md) | `$nl2hw-research` | 用户目标 | 需求来源表与演示脚本 |
| S | [标准与测评依据](nl2hw-standards/SKILL.md) | `$nl2hw-standards` | research | 指标溯源与试验矩阵 |
| 01 | [产品定义与需求](nl2hw-brief/SKILL.md) | `$nl2hw-brief` | research、standards | 任务书草案、八项确认表、需求矩阵与责任表 |
| D | [同类产品实拍检索](nl2hw-design-reference/SKILL.md) | `$nl2hw-design-reference` | brief | 外观分档与实拍来源表 |
| 02 | [架构、预算与接口](nl2hw-system/SKILL.md) | `$nl2hw-system` | brief | 接口表和最难闭环试验卡 |
| 03 | [器件库与选型](nl2hw-parts/SKILL.md) | `$nl2hw-parts` | system | 锁版器件卡和资源索引 |
| 04 | [工业设计、结构与运动](nl2hw-mechanical/SKILL.md) | `$nl2hw-mechanical` | parts、design-reference | 参数化装配、STEP 和接口量规 |
| 05 | [电路、电源与 PCB](nl2hw-pcb/SKILL.md) | `$nl2hw-pcb` | parts | 原理图、PCB、实连网和制造层 |
| 06 | [互连、线束与装配](nl2hw-harness/SKILL.md) | `$nl2hw-harness` | mechanical, pcb | 逐线表、路径与回路证据 |
| 07 | [执行器、传感器与物理模型](nl2hw-plant/SKILL.md) | `$nl2hw-plant` | parts | 带适用域的模型卡和校准记录 |
| 08 | [虚拟 MCU 与外设](nl2hw-mcu/SKILL.md) | `$nl2hw-mcu` | parts | 平台锁及固件探针轨迹 |
| 09 | [产品交互与任务交接](nl2hw-interaction/SKILL.md) | `$nl2hw-interaction` | system | 交互契约与可重放事件序列 |
| 10 | [固件、驱动与控制](nl2hw-firmware/SKILL.md) | `$nl2hw-firmware` | pcb, mcu, plant, interaction | 固件源码、镜像、映射与时序记录 |
| 11 | [整机适配与联合仿真](nl2hw-integration/SKILL.md) | `$nl2hw-integration` | harness, firmware, interaction | 自动绑定记录和同步闭环轨迹 |
| 12 | [试验设计与独立验收](nl2hw-verification/SKILL.md) | `$nl2hw-verification` | integration、standards | 冻结试验清单、裁判和回归结果 |
| 13 | [样机、制造与检验交接](nl2hw-production/SKILL.md) | `$nl2hw-production` | verification | 受控制造清单、首件检查与试产记录 |
| 14 | [参考解、替代解与留出](nl2hw-oracle/SKILL.md) | `$nl2hw-oracle` | verification | 两套可重建正例、干预和留出证据 |
| 15 | [公开包、盲测与发布审核](nl2hw-release/SKILL.md) | `$nl2hw-release` | oracle | 公开清单、隔离复跑和分母报告 |
| 16 | [维护、返修与版本迭代](nl2hw-feedback/SKILL.md) | `$nl2hw-feedback` | production | 变更单、验证差异与回滚记录 |

## 安装与调用

保留 `nl2hardware-builder` 和 `nl2hw-*` 为同级目录。安装到约定的技能根目录（例如用户的 `.codex/skills/`），不要将整个仓库当作单个 Skill，也不要只拷贝总入口。历史同名目录先另存到技能目录之外并核对本地修改。以下命令在**本 README 所在目录**运行，检测到已有同名目录会在复制前停止。

```powershell
$base = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$dest = Join-Path $base 'skills'
$dirs = @(Get-ChildItem -Directory -Filter 'nl2h*' | Where-Object { Test-Path (Join-Path $_.FullName 'SKILL.md') })
if ($dirs.Count -ne 20) { throw '请检查技能目录是否完整' }
foreach ($dir in $dirs) { if (Test-Path (Join-Path $dest $dir.Name)) { throw "已有 $($dir.Name)，先备份或合并" } }
New-Item -ItemType Directory -Force $dest | Out-Null
foreach ($dir in $dirs) { Copy-Item -LiteralPath $dir.FullName -Destination $dest -Recurse -ErrorAction Stop }
```

使用支持技能发现的客户端重新加载后，用 `$nl2hw-pcb` 等名称指明要做的环节。未安装也可以直接让开发者按相应 `SKILL.md` 工作。严禁把作者侧套件、参考答案和隐藏试验一起挂给参试 Agent。

```text
$nl2hardware-builder 根据这份产品任务书梳理依赖；只做到最小闭环，不下单、不启动盲测。
$nl2hw-harness 已有冻结装配与 PCB，仅复核弯曲半径、针位和回流，不重新设计产品。
$nl2hw-verification 检查工况刺激是否真的到达负载，区分无效夹具和真实设计失败。
```

## 只迭代一个 Skill

`flow.py` 和 `task.py` 只需 Python 标准库。下列命令仍从本目录运行。`plan` 按依赖输出最小阶段集合，`--available` 表示已有经复核的等价输入，可重复指定；`impact` 包括变化本身及所有传递下游，**不是自动执行或放行**。

```bash
python nl2hardware-builder/scripts/flow.py plan design-reference
python nl2hardware-builder/scripts/flow.py plan product
python nl2hardware-builder/scripts/flow.py plan benchmark --json
python nl2hardware-builder/scripts/flow.py plan harness --available mechanical --available pcb
python nl2hardware-builder/scripts/flow.py impact pcb
python nl2hardware-builder/scripts/task.py realism TASK  # 产品档
python nl2hardware-builder/scripts/task.py audit TASK    # 基准档，含两套 R1
python -B -m unittest discover -s tests -v
```

调整阶段方法只改对应 `SKILL.md`，触发边界同步检查 `agents/openai.yaml`。调整交付物或依赖时，先改 `references/flow.json`，再更新上下游入口、此表和回归用例；改变验收口径则新增冻结版本，不能重判旧成绩。通用作者契约只在总入口下维护一份。技能版本由 Git 提交号定位；题包另记协议、工具锁和评测器版本。
