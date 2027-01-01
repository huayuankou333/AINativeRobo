---
name: nl2hw-release
description: 用于基准题交付前的可见性审查、镜像隔离、独立盲测统计与版本发布审核。
---

# 15｜公开包、盲测与发布审核

**[R1 整机必查](../nl2hardware-builder/references/realism.md)**　先核对两套 R1 预审和独立复验证据，再发布。展示回放、主机代控、悬空机构或碰撞体代替产品外观只能标为局部探针。

**从这里开始**：[参考解、替代解与留出](../nl2hw-oracle/SKILL.md) 的两套可重建正例、干预和留出证据。已有等价输入可直接使用；缺失时标明影响与假设，不自动扩大范围。仅使用当前角色获准的数据。

## 工作方法

发布前对照 [D 实拍来源表](../nl2hw-design-reference/SKILL.md) 逐图复核任务书、附件和公开目录。剔除自绘、生成、渲染、无出处或无分发许可的参考图；只给链接不能满足离线 B 档。

1. 逐条核对交给参试者的决策。只发获授权的任务、工具和库、设计与提交契约、目录及烟测。检查示例、生成器、诊断、压缩包内部、挂载、运行时缓存和镜像层。删去答案而非条件；移走候选输入后仍可直接生成整机的工具应缩减或改组。
2. 对实际交付树执行 public-files，把报告写到 TASK/reports 而非 public 内。填 decisions、environment、tool_test、parity、shortcut 和 reviewed_sha256；任何内容或执行位变化都需重审。审计后仍须独立复核，不能把结构检查当通过。
3. 只有用户明确批准盲测及预算才启动新试次。做题与裁判分离：新上下文只读白名单，终止参试进程并冻结提交后，在独立环境重建，不向参试端返回隐藏答案。区分开发、返修、重试、独立试次、基础设施与真实失败。发布前检查授权、版本、复跑入口、角色和有效分母。

## 验证与交接

尝试空模板和公共捷径，检查运行时访问、缺交、超时、未激发和异常归因。未做独立 Harbor 验证就写未测；待签核只交审核意见。用户仅要审查时不推送、发布或启动试测。

交付 **公开清单、隔离复跑和分母报告**。附版本、输入摘要、复跑方法、观察值、未决项和受影响接口。局部工作只声明本阶段证据；需要继续时按[流程图](../nl2hardware-builder/references/flow.json)找直接下游。基准作者按需核对：[disclosure](../nl2hardware-builder/references/disclosure.md) · [validity](../nl2hardware-builder/references/validity.md) · [oracle](../nl2hardware-builder/references/oracle.md) · [contract](../nl2hardware-builder/references/contract.md)。


项目采用 NL2Product D1 时读[计分与准入边界](../nl2hardware-builder/references/scoring.md)。
