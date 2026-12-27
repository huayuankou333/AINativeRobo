# AINativeRobo · 开发题库

[项目介绍](https://github.com/huayuankou333/AINativeRobo/tree/main) · [题目准入与审核](https://github.com/huayuankou333/AINativeRobo/tree/task-admission)

本分支保存开发中的题目、内部参考解和验证证据。**收录不等于正式入库。** 工况、改版和实验次数不重复计题。

| 题目 | 输入与设计责任 | 当前状态 | 入口 |
| --- | --- | --- | --- |
| [T03.03 · 双人共享便携蓝牙音箱](tasks/T03.03-echo/) | 固定外壳、PCB 和线束；设计控制核心、板端固件及交互恢复逻辑 | 开发专项，联合诊断 12/13，整机未通过 | [Agent 题面](tasks/T03.03-echo/public/TASK.md) · [联合仿真](tasks/T03.03-echo/joint/) · [逐项得分](tasks/T03.03-echo/joint/evidence/score.csv) |

## 交付给 Agent 时

`public/` 指题目允许下发的输入，不代表仓库公开。**不要共享本分支、提交历史、整仓 ZIP 或本机工作目录。** 参考解、留出场景、诊断记录和网站中均有答案信息。请从干净检出的 `tasks` 分支根目录执行：

```bash
python -B tasks/T03.03-echo/check_snapshot.py --export-public T03.03-public.zip
```

该命令先校验三套清单，再仅打包题目允许的 79 个文件。把生成的 ZIP 单独交给参试者。它是原版研发题包，不是已认证的 Harbor 任务。

## 新任务如何组织

每道题在 `tasks/` 下设独立目录。记录产品需求、输入档位、准入状态和证据版本；区分 Agent 材料与仅验收端可见的文件。新题按[准入细则](https://github.com/huayuankou333/AINativeRobo/blob/task-admission/admission.md)准备独立 Harbor 环境、冻结提交与复核记录。需要复跑或返修时使用副本，保留原始快照和失败证据。
