# T03.03 · ECHO 双人共享便携蓝牙音箱

[返回题库](../../README.md) · [任务书](public/TASK.md) · [查看参考解](reference/README.md) · [联合验证报告](joint/README.md) · [80 项评分表](joint/evidence/score.csv)

**开发专项 · 2026-12-26 · 整机未通过。** 两个人轮流使用同一台便携音箱。手机暂停后，用户希望按一下机身中键就能续播；若只是短暂卡顿，用户按下中键反而是在要求停止。设备怎样区分这两个意图？

本题固定 T03-Board-02 Rev A 的板、壳、线束和按键，要求实现控制核心、ESP32 应用和异常恢复，不是让 Agent 从零画板、设计外壳或自行定义全部手势。下面三份工程是**同一道题**的不同用途，不是三次独立盲测。

| 目录 | 使用者 | 内容 |
| --- | --- | --- |
| [`public/`](public/) | 受测 Agent，唯一可下发目录 | 任务书、只读硬件、占位核心、编译入口与 15 条公开场景。占位核心保持静音，预期不会全过。 |
| [`reference/`](reference/) | 出题方 | 控制器、板级固件、主机与 WASM 桥、冻结用例和研发轨迹。用于重建原参考实现。 |
| [`joint/`](joint/) | 评测与联调人员，**最新版** | 电路、机械与应用联调，A/B 重建、13 组工况、面板操作对照、评测证据、离线交互网页。 |

## 先看产品，再看失败在哪里

![T03.03 联合仿真交互面板](joint/review/overview-local.png)

在本地用 Chrome 或 Edge 打开 [joint/review/Echo.html](joint/review/Echo.html)。这是原展示提交 `2b4da0a` 的同一文件。GitHub 文件页不运行 HTML；原报告中的 Pages 地址是历史发布记录，当前使用离线页面。

1. 连接手机 A，短按中键开始播放。在手机端暂停，再按一次机身中键。正常通知下应恢复出声。
2. 打开评分详情，选择「查看失败轨迹」。对照 [正常通知](joint/evidence/jointA/remote/trace.csv) 与 [通知丢失](joint/evidence/jointA/unknown/trace.csv)。只少了一条消息，续播命令就变成了暂停。
3. 查看 [7 步面板复验](joint/evidence/panel/comparison.json)：正常 7/7，漏通知 4/7。网页在本机运行控制核心，曲线来自已保存的沙盒重放，不是浏览器实时重跑电路仿真。

## 工程与证据

[原理图](joint/input/pcb/Echo.kicad_sch) · [PCB](joint/input/pcb/Echo.kicad_pcb) · [整机 STEP](joint/input/cad/Echo.step) · [线表](joint/input/cad/wirelist.csv) · [控制核心](joint/firmware/src/engine.h) · [板端应用](joint/firmware/src/main.cpp) · [重建对照](joint/evidence/rebuild.json)

控制核心在原夹具下通过 50/50 条场景，联合诊断通过 12/13 个工况。两组试验测量对象不同，不能相加。手机暂停通知丢失时单击续播失败，触发整机必过项。此处保留评测协议 v2 草案修订 34 的[原始记录](joint/evidence/score.json)，不按后续 ID-01 规则追溯改分。

| 分值 | R 重建 | C 结构 | P 电路与 PCB | W 线束 | I 交互 | F 整机功能 | 总计 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 已获 | 10 | 8 | 7 | 5 | 13 | 18 | **61** |
| 已判 | 10 | 8 | 7 | 5 | 14 | 20 | **64** |
| 待验证 | 0 | 7 | 8 | 5 | 6 | 10 | **36** |
| 满分 | 10 | 15 | 15 | 10 | 20 | 30 | 100 |

3 分确定未获，36 分缺证据，不能将 61/64 折算为百分制。结果不是一次新的盲测、真实蓝牙互操作或实物安全认证。

## 如何复核

在本题目录运行，建议先使用干净副本：

```bash
# 只读校验 3 套 SHA-256 清单和对应文件（Python 3.10+）
python -B check_snapshot.py
# 重编参考核心，核对原生程序与 WASM 轨迹（另需 ziglang 0.13.0、g++、Node.js 22）
python -B reference/verify.py
# 在副本上复核联合证据、重写计分表并生成离线页面，不会重新求解电路
python -B joint/page.py
```

完整仿真需已配置的 Linux 研究沙盒，在 `joint/` 内执行 `bash replay.sh`。工具链、外部基线和范围见[复核与归档](joint/README.md#复核与归档)。尚未做成可独立交付的 Harbor 镜像；题目仍需补齐通知缺失时的可观测性、校准和隔离预演才能重新申请准入。
