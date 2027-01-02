# 03 · 具身机器人 · Embodied robotics

[← 案例库](../README.md)　 /　 [个人与户外电子](personal.md) ← 上一领域　 /　 下一领域 → [科研仪器](science.md)

## TALO · 移动操作机器人

<p align="center"><img width="38%" alt="移动操作机器人 · 1" src="../assets/talo.webp"> <img width="38%" alt="移动操作机器人 · 2" src="../assets/talo-detail.webp"></p>

*产品设计示意*

**产品需求**　在仓库中收到取件指令后，机器人应前往指定货架，抓取周转盒并送到交接点。有人靠近时要暂停。

**整机设计**　底盘负责移动，腕部相机辅助夹爪对准周转盒。机械臂和底盘共用作业状态，操作员可在机身上暂停或确认恢复。

**计划如何验收**　改变货架位置与周转盒朝向，检查抓取和交付。模拟行人靠近，检查暂停与恢复；再遮挡目标或中断抓取，确认机器人不会误报完成。

> 概念设计，尚无整机仿真或实物验收结果。

<details>
<summary>English · Mobile manipulator</summary>

**Brief**　On request, the robot should travel to a shelf, pick up a tote and deliver it to a handoff point. It must pause when a person approaches.

**Design**　A wheeled base carries a camera-guided arm. The base and gripper share a job state, and a physical control lets an operator pause or confirm a restart.

**Proposed checks**　Vary shelf position and tote orientation. Simulate a pedestrian approaching and check the pause and restart. Hide the target or interrupt the grasp and check for false delivery reports.

Concept only. No whole-product simulation or physical acceptance result is available.

</details>

---

[← 案例库](../README.md)　 /　 [个人与户外电子](personal.md) ← 上一领域　 /　 下一领域 → [科研仪器](science.md)
