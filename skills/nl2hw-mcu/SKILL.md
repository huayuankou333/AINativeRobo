---
name: nl2hw-mcu
description: 用于验证目标 MCU、虚拟板和外设仿真能否从复位执行目标程序并产生真实事务。
---

# 08｜虚拟 MCU 与外设

**[R1 整机必查](../nl2hardware-builder/references/realism.md)**　正式运行必须从复位执行目标 ARM 裸机镜像，核对指令入口、时钟、中断、寄存器与外设事务。host、partial、na、unknown 仅记录覆盖边界，均不具备整机准入资格。

**从这里开始**：[器件库与选型](../nl2hw-parts/SKILL.md) 的锁版器件卡和资源索引。已有等价输入可直接使用；缺失时标明影响与假设，不自动扩大范围。仅使用当前角色获准的数据。

## 工作方法

1. 按指定芯片和必需外设列能力表。锁仿真器、编译器、链接脚本、时钟树、寄存器模型及授权；先用最小试件，不等产品固件完成。不能把同系列芯片替换叫作原目标验证。
2. 从复位加载实际目标镜像，检查启动、时基、中断与必要的 DMA；以寄存器/总线级刺激触发输入、处理与输出，外设按时钟和复用功能响应。保留 boot、sensor_io、peripheral_output、closed_loop、disconnect、reset 证据，并说明哪些只是探针、哪些是正式固件。
3. 分列 target / partial / host / na / unknown 和驱动归属 solver / partial / provided / unknown。没有 MCU 要有产品依据；宿主调度仿真不等于宿主代替 MCU。替代栈、外设缺口和不可测时序要明确报告。

## 验证与交接

用错误设备地址、丢失中断或异常事务与恢复对照；若设备断开仍返回业务成功，检查宿主旁路。探针成功不自动升级最终固件的层级。

交付 **平台锁及固件探针轨迹**。附版本、输入摘要、复跑方法、观察值、未决项和受影响接口。局部工作只声明本阶段证据；需要继续时按[流程图](../nl2hardware-builder/references/flow.json)找直接下游。基准作者按需核对：[simulation](../nl2hardware-builder/references/simulation.md) · [closure](../nl2hardware-builder/references/closure.md) · [contract](../nl2hardware-builder/references/contract.md)。
