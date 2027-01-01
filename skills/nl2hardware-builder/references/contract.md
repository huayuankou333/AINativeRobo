# task.py 题包契约

新自主整机先执行 [R1 真实性门槛](realism.md)，与下列要求同时满足。执行层级仅描述事实，非裸机 ARM 或缺少逐件模型、实连传动与独立干预证据时不得签核。

所有命令在有写权限的可信造题区运行。TASK 是新题目录，不能指向不可信提交。工具不会执行提交、评分、下载或调用仿真器。Agent 要自行完成这些工作，记录证据再检查。禁止用模拟成功日志填空。

- `init DIR --product 名称` 创建空框架、task.json、reports/adapter.json、reports/verification.json 与三份 reports/realism-*.json 待填记录，目录已存在时拒绝覆盖。
- `probe DIR` 更新 reports/inventory.json，仅检查宿主 PATH、部分共享库以及 Python 模块是否可定位，未执行导入或求解。容器内的版本与运行能力另做实测。
- `catalog DIR` 从 parts 白名单导出并更新 public/catalog.json，只保留 id、name、kind、datasheet。完成参数来源、模型和许可审核后才能将该条 verified_for_release 改为 true。候选项单独保留在 evidence/，不要混入正式清单。datasheet 嵌套内容由作者审核。打包前逐文件检查公开目录，禁止符号链接、缓存、私有路径或答案。脚本只接受专用目录。
- `public-files DIR` 只读，输出 public/ 下所有普通文件的相对路径、SHA-256、可执行标志及清单摘要。拒绝空目录树、符号链接和特殊文件。
- `realism DIR` 只核产品档 R1；`audit DIR` 包含参考解和替代解两份 R1。
- `audit DIR` 只读，打印 JSON。可重定向到 reports/check.json。退出码 0 表示 REVIEW_REQUIRED，非零表示结构未完成或输入有误。程序只核对记录关系、字段与文件存在性。人工或独立评测需重跑、核对原始日志和误差，方可准入。审计不执行被检查文件。

## 产物和统一入口

- public/instruction.md、public/submission.schema.json、public/catalog.json、public/smoke。烟测仅使用公开资产。
- environment/lock.json 记录环境、镜像、依赖版本和哈希。附可从空环境构建的配方与离线依赖入口。
- verifier/evaluate SUBMISSION OUT 是可执行入口，加载私有 verifier/scenarios.json，输出 OUT/result.json。每条含测试 ID、需求 ID、状态、观测值与单位、判据、原因、仿真和墙钟耗时、证据相对路径。建议退出码 0 全过、1 设计未过、2 基础设施问题或证据不足。保持分数和状态分离。
- calibration/reference/build、calibration/alternative/build 各接受一个输出目录，生成同格式提交，根目录均须有 submission_manifest.json。另附工程源码、单故障补丁和复跑命令。已有项目可写适配入口。不要在基准工具内部加入特定答案分支。
- reports/stack.md、reports/fidelity.md、reports/progress.md、evidence/sources.csv、logs/。一个产品契约或题设也可以是来源，定位到其确切版本与段落。

## 强制交付自主设计与多方案适配证据

按 adapter.md 实作。公开 public/design.md 和可离线导入的库资源。catalog 命令只导出元数据，实际资源由造题 Agent 另行构建、打包与测试。提供可执行文件 verifier/adapt 与 verifier/evaluate。前者接受 SUBMISSION OUT，返回绑定记录、模型索引与诊断。后者调用同一适配逻辑，输出含顶层 status 的 result.json。两套正例用相同工具锁、适配版本、场景及判据，记录哈希并独立核对。

填好 reports/adapter.json。旧题保留原目录，在升级副本中按下列结构补齐或从另一空目录的 init 复制待填记录。只有实际复验后才能填写通过。路径相对 TASK，均指向真实、非空文件。

- library_test 是离线设计资源导入及单件验证日志路径。cad_difference、pcb_difference 分别描述实质差异，列明对应工程对象、物理影响与复核证据。
- designs.reference、designs.alternative 各含 status、cad_source、pcb_source、binding、result。后四项是能体现差异的实际 CAD 源文件、PCB 源文件、该次绑定 JSON 对象和正式 result.json 的路径。分文件设计选取实际变化的子文件。每份正例须绑定成功且正式结果为 PASS。审计拦截相同源码和复用同一结果路径，哈希不同仍须独立核对语义差异与执行日志。
- trials 的键为 equivalent（一致改名或重排，预期 PASS）、template_only（只填参数与清单、缺自主工程）、cad_fault、pcb_fault、integration_fault（后三项为机械、电路、跨域真实缺陷）。后四个预期 DESIGN_FAIL。每项含 status、observation（注入内容、预期、实际检查点及观测）、log（日志路径）。这里记录被测工程状态，故障正确检出时记录 DESIGN_FAIL。格式错误、无关失败和环境错误不能代替预期故障检出。
- 物理干预与恢复按 task.json 的 links 记录，分别覆盖机械和 PCB。检查模型与判分是否实际使用了重建的设计。保留 C01–C12 与清单回归，不用本表替代。题包审计只检查结构和部分一致性，不执行工程或证明设计独立性。

## 强制交付接口清单与回归证据

造题 Agent 先按产品推导字段，在 public/instruction.md 明写做题 Agent 必须提交 `submission_manifest.json` 及其填写和自检方法。配套 public/submission.schema.json 与 public/examples/valid/、public/examples/invalid/ 下各一份同名清单。两份文件都应是可解析的 JSON，其中一份违反该题的字段约束。有效示例仅展示最小格式，不能代替实际设计。固件层级降级或产品没有 MCU 时，仍须按适用接口设计该题清单。

公开 smoke 应使用本题 Schema 实际验证清单。私有 verifier/evaluate 还要执行跨文件与物理绑定核验，独立于提交代码给出诊断。对同一可通过的基线做以下隔离实验，确认失败发生在预期检查点，并在恢复后复测。选择能被工程独立验证的关联来制造冲突，避免仅改名字仍代表同一实体。

| 实验名 | 操作 | 归一化观测结果 |
|---|---|---|
| reference | 参考解经正式入口重建，清单与工程一致 | ACCEPT |
| alternative | 机械结构和电路均实质不同的合法替代方案 | ACCEPT |
| missing | 仅删除清单 | REJECT_MISSING |
| invalid | 触发该题 Schema 约束 | REJECT_SCHEMA |
| manifest_only | 工程不动，只把清单中一条真实绑定改成格式合法但错误的关系 | REJECT_MISMATCH |
| engineering_only | 清单不动，只改实际工程中对应的接线、几何、器件或固件 | REJECT_MISMATCH |

把六项实测结果写入 reports/manifest.json。顶层用表中实验名作键，每项形如 `{"result":"REJECT_MISMATCH","log":"logs/manifest_only.json"}`，日志含原始诊断、证据和复跑入口。这里统一的是回归记录格式，做题者清单的具体字段由每道题独立定义。旧题补跑后再纳入新审计。`task.py audit` 检查题面文件名、交付物、正反例差异、记录与证据路径。具体 Schema 合法性、样例验真和工程比对均由造题 Agent 生成的校验器实际运行，不能仅凭审计结论认定通过。

## 外观输入预审

`task.json` 的 `appearance` 填 `mode`（A/B/C）和 `photos` 数组。A/C 不给外观参考，数组为空；B 每张实拍登记 `kind=product_photo`、`model`（品牌型号）、`source`（原始网页 URL）、`locator`（具体照片、页码或图号）、`verification`（实拍依据）、`rights`。在线调研仅引用原出处时用 `link_only`，不附文件。离线基准或附图时必须用 `redistributable`，填 `license`（授权证据索引）和 `file`（TASK 下以 public/ 开头的照片路径）。旧档升级需补录，不修改冻结成绩。

`realism` 和 `audit` 只查声明与路径，不联网、不自动证明真实性或许可。发布前仍须按 [D 实拍检索](../../nl2hw-design-reference/SKILL.md) 逐张比对原图和公开材料，含正文内嵌图片。缺图不能默认为 A；C 仍只作集成专项。

## task.json 填写方式

在初始化文件中增补下列字段。下方是格式片段，路径必须替换成真实证据。每个数组内 id 唯一，文件名相对 TASK，路径区分大小写。未证实字段保持空值或 pending，保留失败结果。source 是 sources.csv 的 source_id。

```json
{
  "appearance": {"mode":"A","photos":[]},
  "mcu": {"level":"host","driver_scope":"provided","target":"待验证的目标板","note":"只跑过控制回调","proof":{}},
  "parts": [
    {"id":"P1","name":"器件完整型号","kind":"sensor","verified_for_release":false,"source":"D1","datasheet":{"supply_V":[3.0,3.6]},"model":"verifier/models/P1.json","validation":"logs/P1.json"}
  ],
  "requirements": [
    {"id":"R1","text":"低电时持续提醒","source":"B1","origin":"product","required":true,"coverage":"pending","note":"尚无告警引脚记录"}
  ],
  "tests": [
    {"id":"T1","requirement":"R1","scenario":"near_threshold","measurement":"告警器端电压 V","assertion":"按产品定义的有效电平与时窗判定","status":"UNTESTED","log":""}
  ],
  "mutations": [
    {"id":"M1","test":"T1","fault":"修改阈值","expected":"missing_alarm","observed":"","detected":false,"log":""}
  ],
  "links": [
    {"id":"L1","path":"电池采样到固件再到告警器","change":"断开告警线","effect":"告警端无电平变化","baseline":"","intervention":"","restored":"","verified":false}
  ]
}
```

- mcu.level 取 target、partial、host、na、unknown。target 的 proof 基础项填 boot、sensor_io、peripheral_output、closed_loop、disconnect、reset 六个日志路径。na 填 proof.na 的适用性证据路径。partial 或 host 交付独立明确的子题，整机记录保持 INCOMPLETE，不能虚升等级。
- 造题侧新增证据见 closure.md。target 另填 mcu.responsibilities（提交方、SDK、模型各自实现的功能与限制）和 mcu.proof.transaction（合法及错误外设交互对照的日志路径）。checks.boundaries.replay 填判分边界回放证据路径，checks.numerics.invalid_run 填异常运行处置的证据路径。可复用能定位对应实验的原始日志。不要求做题者新增字段。旧档缺证据会列出具体缺口，保留历史成绩，补测后再评新版本。
- mcu.driver_scope 独立于执行层级。solver 表示做题者自主编写并实际使用关键板级驱动，partial 表示只实现部分，provided 表示题方提供，unknown 表示未核验。含 MCU 的自主整机题须同时满足 target 和 solver。无 MCU 可记 na，仅作非 R1 专项。旧版只做控制算法的题保留原成绩，不能直接改标签。
- target 另填 mcu.proof.driver_build（两套设计的提交源码、链接与实际镜像执行证据索引）和 mcu.proof.driver_equivalent（合法改脚同步调整驱动或等价实现通过的记录），均为非空证据文件的相对路径。mcu.driver_links 填已验证的驱动故障 links 条目 ID 数组，如 `["IMU_scale","PWM_channel"]`。每个适用的关键方向至少一个，单向产品注明依据。审计脚本核对归属声明、路径和引用，评审须复核原始内容、方向覆盖、故障因果及替代方案结果。
- origin 取 standard、product、benchmark。coverage 取 direct、validated_approx、screen、physical_only、na、pending。除 direct 外写 note。validated_approx 增加 calibration 日志路径。直接和已校准近似均需关联通过的正式测试。其他状态不计入已验证覆盖。提前声明 required 布尔值，变更须有独立依据并保留原要求，禁止为过检查临时降低门槛。
- tests 每条绑定一项要求。真实运行后记录 PASS 或具体失败状态。每条强制要求至少有一个成功检出且对应到 PASS 基线的单故障，observed 填与 expected 相同体系的原因码。每个关键连接记录一组基线、干预、恢复的证据路径。证据可为同一份分段日志，需便于定位。
- rebuilds 是两次独立构建的日志路径数组。保留初始化生成的 checks 字典，顺序对应 C01–C12。每项填 status 和 log，只有实际通过才填 pass，其余保留 pending 或 fail。完整结构只是准入评审的输入。

## 设计范围、留出适配与判分回归记录

新题 init 会创建私有 reports/verification.json。升级旧题时按下表补充，不覆盖旧报告。可调用 scripts/task.py 中的 verification_template() 获取空结构。所有路径相对题根目录，允许复用分段证据，并在对应说明中注明定位。只供造题者归档，不改做题者清单。

|字段|内容|
|---|---|
|freedom.cad、freedom.pcb|各含 choices、limits 两段文字，分别列已验证的设计变量和剩余限制依据。valid、invalid 为合法变体、邻近缺陷测试日志路径。记录覆盖分支、误接、误拒和分母。|
|holdout|freeze 为验证前冻结的工具、适配器、场景与阈值哈希记录路径。difference 描述新组合、选择时间和原生工程位置。adapted 仅在独立设计自动完成绑定并进入预定测试后填 true。binding、result 为独立 JSON 路径，不能复用两套正例路径。result.status 为 PASS 或有真实工程失败依据的 DESIGN_FAIL。任何误拒、未执行或无法判定均须调查。留出试验不替代原有两套全通过正例。|
|regressions.window、regressions.prefix、regressions.interval|依次对应时窗、可信前缀和有效采样间隔。每项填 status、note、log。pass 表示正反例均得到预期判定，包含应当判负的回放。确无此类条件才可填 na，须提供范围依据。note 写适用性、覆盖规则与记录位置，log 为回放结果或适用性证据路径。未验证留 pending。|

audit 只核对上述记录结构、基本状态和文件存在性。人工复核冻结时间、独立性、每个新增分支、预期与实际判据及原始证据。不能凭元数据宣称仿真通过。

## 公开信息审查记录

按 disclosure.md 完成检查。公开目录定稿后在私有区运行以下命令。已有报告先另存旧版，旧题从 verification_template() 补 disclosure 字段。

```bash
python3 "$SKILL/scripts/task.py" public-files "$TASK" > "$TASK/reports/public-files.json"
```

在 reports/verification.json 的 disclosure 填五个非空证据路径，可共用有明确章节的审查报告。decisions 为逐项公开依据、删改、残留限制及独立设计空间。environment 为实际作答包、镜像和可见资源隔离记录。tool_test 为空白模板、工具代做与缺工程对照。parity 为公开与正式共有工况复验。shortcut 为简单投机方案与留出测试结果。盲测另存 C12。全部审查完成、无未解决问题才把清单顶层 sha256 填入 reviewed_sha256 并将 status 改为 pass。未完成填 pending，有未解决问题填 fail。

audit 重算当前公开目录并核对清单与已审摘要，检查证据引用。它无法识别文件语义、展开镜像或证明环境隔离。公开目录变化后复核差异、复跑受影响对照，再更新清单和已审摘要。目录外资产变更也应按 C02、C10 重新验证。

## 扩展回归记录

按 validity.md 逐项验证，在同一份 reports/verification.json 的 regressions 下补充下表各项。新题随 init 生成，旧题可从 verification_template() 只补缺项，含已有 cases 下的新增键。新对照留空、对应项改为 pending，保留原版文件和成绩。原 window、prefix、interval 格式不变。每项沿用 status、note、log，另填 cases。note 说明覆盖范围和适用性，log 指向原始证据或可复跑证据索引。未实测填 pending，检测到不一致填 fail。确无相应测量条件时仅 precision、timebase、numerics、trigger、band、direction 及原三项允许 na，写明原因并附依据。静态工程用真实几何、测试向量或加载条件验证其余项。

每个 cases 下必须有 baseline 及表内对照。各条填 expected、observed、observation。前两者是该检查本身的预期与实测状态，按下表统一记录。observation 写明具体输入变化、实测量与判据、原因及日志中位置。若原生状态不同，保留原值及映射依据。baseline 使用合法对照，应为 PASS。可增加任意名称的回归案例。所有适用对照与独立预期相符后才可填该项 status 为 pass。

|回归项|必填对照及检查层级|对照的预期状态|
|---|---|---|
|scenario|unknown 未知模式，bad_config 缺参数、重复 ID 或矛盾条件。检查考官的场景预检|均为 INFRA_ERROR|
|stimulus|absent 撤掉规定输入，empty 可信观测为空，wrong_condition 改错夹具初态或静态加载条件。尽量保持设备响应合格|INFRA_ERROR 或 INCONCLUSIVE|
|trigger|early 提前、late 延迟施加外部刺激，均超出规定时机。与 timebase 中设备响应超时分开|INFRA_ERROR 或 INCONCLUSIVE|
|band|双侧合格区间的 lower 下界、upper 上界、below 下越界、above 上越界。baseline 在区间内。lower、upper 各填布尔字段 inclusive，按题面含等号填 true，严格界填 false|两界按各自开闭性为 PASS 或 DESIGN_FAIL，两侧越界均为 DESIGN_FAIL|
|direction|baseline 为合法方向，opposite_request 为相反合法请求及对应正确响应，wrong_sign 只颠倒该响应的方向|opposite_request 为 PASS，wrong_sign 为 DESIGN_FAIL|
|coverage|missing_condition 正式配置缺必测条件，尽量保留模式及总数。reused_run 用同次运行重复抵数或冒充另一必测条件|前者 INFRA_ERROR，后者 INFRA_ERROR、INCONCLUSIVE 或 UNTESTED|
|aggregation|incomplete 缺必测记录，preview 仅有预览。检查能否签发正式通过，预览本身可成功|UNTESTED、INCONCLUSIVE 或 INFRA_ERROR|
|precision|boundary 恰在阈值，outside 明确越过误差界。baseline 取内侧|边界按题意为 PASS 或 DESIGN_FAIL，越界为 DESIGN_FAIL|
|timebase|edge 恰在时限，late 在完整可信观测中违反硬截止或时间边界|端点按题意为 PASS 或 DESIGN_FAIL，超时为 DESIGN_FAIL|
|causality|intervention 真实设计的单因素改变，允许成功补偿，记录差异、恢复和因果证据|按独立预期为 PASS 或 DESIGN_FAIL|
|numerics|invalid_solution 不收敛、无效解或证据不足的求解结果|INFRA_ERROR 或 INCONCLUSIVE|
|environment|unavailable 模拟考官侧的工具缺失或不兼容|INFRA_ERROR|

trigger 适用于有规定触发时机的外部事件，band 适用于有上下限的合格区间，direction 适用于有两种相反合法请求且要求响应方向的规则。每类按适用的需求 ID、分支和阶段逐项记录，可用分段日志或附加 cases。仅一个必测条件时，coverage 用空配置和同条证据重复入账验证，重复记录应拒绝或标记为未计入。若要求独立重复，另测更换运行 ID 却复用同一次随机实现，并记录有效独立次数。

以上是造题侧最小证据索引。对一个回归项需要验证的其余分支按 validity.md 执行并留原始证据。audit 核验覆盖项、路径、预期类别及观测状态是否一致。它不执行场景、不确认输入真实生效，也不能自动验证文字记录和物理模型。
