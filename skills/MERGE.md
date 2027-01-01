# 合并记录与旧版迁移

**R1 增量。** 在原合并版上扩展 `task.py`、`flow.py` 和[作者契约](nl2hardware-builder/references/contract.md)。旧档按冻结版本复现；升级在新副本中补全[真实性证据](nl2hardware-builder/references/realism.md)，缺项不自动继承。

## 三份输入

| 输入 | 取舍 | 落位 |
|---|---|---|
| `nl2hardware-builder (5)` | 保留自主 CAD/PCB 与关键驱动、真实器件、多方案自动适配、闭环干预、C01–C12、留出与数值回归 | 工程阶段 01–12、作者阶段 14–15；原单体的强制条款收在[自主整机档](nl2hardware-builder/references/authoring.md) |
| `nl2hardware-builder (6)` | 对比文件后以兼容增量版为底本，不同时安装两套同名入口。继承公开决策审查、运行环境隔离、公开树摘要和工具代做审计 | [disclosure](nl2hardware-builder/references/disclosure.md)、[contract](nl2hardware-builder/references/contract.md)、[task.py](nl2hardware-builder/scripts/task.py) 与 15 |
| 本地 `simulation-oracle-builder` | 提取独立开发区、预算与停止条件、搜索和重建分离、整组留出污染处理、独立复跑和试次归因；不把其他基准的满分约定强加给本仓库 | [参考解规则](nl2hardware-builder/references/oracle.md)、12、14–16 |

原压缩包名称中的 5/6 是文件序号，不假定为正式发布版本。原始输入 SHA-256：

```text
5    0d95f2105fd9764474bd96b1189b865a5191d4dcb981e774ff68af6de8018508
6    2fc96e9f274e0a7c1f74faf8cc857748e922d6c290e1f32123a37cb720ba94b0
local d4e84dab4f556eb9cfdc113bd31e7416a8306f41097fb80b5fc041f62e318a35
```

本地来源按 `SKILL.md` 文件字节计算。工具目录未找到另一个同名本地硬件包。仓库 `da0a95b` 的 NL2Product v0.1、ID-01 与 D1 汇总规则是项目约束，不另算一份 Skill。新增交接、样机、制造与返修流程用于覆盖研发全程，不代表原项目已完成试制。

## 旧包如何升级

- 调用 `$nl2hardware-builder` 和 `scripts/task.py` 的路径不变。保留两版共有的 adapter、balance、closure、evidence、simulation、validity，采用后版的 acceptance、contract、disclosure 和脚本。`init/probe/catalog/audit` 仍在，新增的 `public-files` 一并保留。旧版专门资料仍可从[总入口](nl2hardware-builder/SKILL.md)按需读取。
- 不在旧目录重新 init。另建空白作者档案，对比 reports/verification.json，向**升级副本**补 disclosure、回归和缺失证据。对最终公开树运行 public-files，人工核查压缩包、实际挂载和工具行为，复验后再绑定 reviewed_sha256。历史盲测不追改。
- 审计器为自主整机档服务，**INCOMPLETE** 表示缺项，**REVIEW_REQUIRED** 仅表示待独立复核。它不是实体求解器、正式 Harbor 入口、量产放行或得分器。专项按声明的任务口径交付，不填假证据让严格档通过。

## 有差异的条款如何处理

| 可能的冲突 | 执行口径 |
|---|---|
| 通用库与关键驱动 | 通用启动代码、SDK、HAL 和非考点驱动可按题给出。若将板级驱动列为自主考点，就不能由题方代写。目标执行层级与驱动归属分列。 |
| 一套产品与两套参考解 | 产品交付可以只有一套；自主整机基准要求机械与 PCB 均实质不同的两套正例，另有冻结后的未见组合。受控集成与专项单列。 |
| 开发期先验证还是先冻结 | 先做物理可行性探针；搜索前隔离留出，每轮开测前冻结工况和判断方法。开发观察不得充作未见留出。 |
| 严格参考解与百分制 | 准入检查针对题目，评分针对提交；按该题冻结版本检查是否满分、是否过门槛、是否可入库，不混为一个结论。 |
| 公开包与内部资料 | 公开必要条件、格式、阈值和调试能力，隔离答案、隐藏参数组合与判分实现。用户授权上传技能不等于授权上传题包、私有 CAD 或运行凭据。 |
