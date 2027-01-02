# 02 · 个人与户外电子 · Personal & outdoor electronics

[← 案例库](../README.md)　 /　 [家居与家电](home.md) ← 上一领域　 /　 下一领域 → [具身机器人](robotics.md)

## ROAM · 离线导航器

<p align="center"><img width="28%" alt="离线导航器 · 1" src="../assets/roam.webp"> <img width="28%" alt="离线导航器 · 2" src="../assets/roam-detail.webp"> <img width="28%" alt="离线导航器 · 3" src="../assets/layers.webp"></p>

*外观、特写和分解图均为概念示意，不是本次盲测提交的 CAD。*

**产品需求**　徒步者在没有网络的山路上标记营地。关机再开机后，设备要能读回营地坐标，给出返程距离和方向。

**整机设计**　按键触发固件检查卫星定位，写入非易失存储器，再用屏幕和振动确认。重启后，用新的定位数据计算返程距离和方位。

**验证方法**　保持固件不变，分别断开卫星接收线路和振动回路。前者应改变定位状态，后者要从负载电流判断是否仍有振动。

### T06 · ROAM-O1-001 · 独立盲测

| 初步得分 | 工况通过 | 整机验收 |
| --- | --- | --- |
| 93/100 | 11/11（100%） | 待定 |

一次受控架构下的独立提交通过了全部机器工况，7/7 组负对照检出。工业设计人评还有 7 分待定，整机尚未放行。这里的外观和分解图是概念示意，不是该次提交的 CAD。

<details>
<summary>English · Offline trail navigator</summary>

**Brief**　A hiker marks a campsite without a network connection. After a restart, the navigator must recall the coordinates and show the distance and bearing back.

**Design**　A button press triggers a position check and a write to nonvolatile memory. The screen and vibration motor confirm the save. On restart, a fresh fix determines the bearing and distance.

**Verification**　Keep the firmware fixed and disconnect either the receiver or the vibration motor. Check the positioning status in the first test and the motor current in the second.

One submission under a fixed architecture passed the machine scenarios. All 7/7 negative controls were detected. Seven industrial design points and engineering sign-off remain open. The illustrations are not the submitted CAD.

</details>

---

## ECHO · 便携蓝牙音箱

<p align="center"><img width="28%" alt="便携蓝牙音箱 · 1" src="../assets/echo.webp"> <img width="28%" alt="便携蓝牙音箱 · 2" src="../assets/echo-detail.webp"> <img width="28%" alt="便携蓝牙音箱 · 3" src="../assets/echo-exploded.webp"></p>

*产品设计示意*

**产品需求**　两个人轮流用手机播放音乐。手机主动暂停后，按一下音箱中键应该续播；网络卡顿时，同一个按键应该暂停播放。

**整机设计**　复用已有主板、外壳和线束。控制核心结合手机回执、音频状态和按键输入决定是否启用功放，并在电压过低时关闭输出。

**验证方法**　分别保留和丢弃手机的暂停通知，重放相同按键操作。同时核对控制命令、功放使能和音圈电流。

### T03.03 · ECHO · 开发联调

| 初步得分 | 工况通过 | 整机验收 |
| --- | --- | --- |
| 61/100 | 12/13（92.3%） | 未通过 |

手机暂停通知丢失后，按一次中键没能恢复播放。这一必过项失败，另有 36 分未验证。结果来自固定硬件上的联合仿真，不是独立盲测。

<details>
<summary>English · Portable Bluetooth speaker</summary>

**Brief**　Two people take turns playing music. After a phone pauses playback, the speaker button should resume it. During buffering, that same button should pause playback.

**Design**　On a fixed board and harness, control software combines phone acknowledgements, audio state and button inputs to gate the amplifier. Low supply voltage must shut the output down.

**Verification**　Repeat the same button sequence with and without the pause notification. Compare the command, amplifier enable signal and speaker coil current.

A missed pause notification prevented one-press resume, a mandatory behavior. Another 36 points were not assessed. This was a fixed-hardware simulation, not an independent trial.

</details>

---

## ARC · 三轴相机稳定器

<p align="center"><img width="38%" alt="三轴相机稳定器 · 1" src="../assets/arc.webp"> <img width="38%" alt="三轴相机稳定器 · 2" src="../assets/arc-detail.webp"></p>

*左：外观概念。右：复评使用的仿真测试架。*

**产品需求**　手持拍摄时，云台要抵消手部晃动。更换相机、切换横竖构图或停止驱动时，相机都应有稳定的支撑。

**整机设计**　把相机支架、三个转轴和驱动板放在同一个装配中。传感器向控制器反馈角度，电机修正姿态，机械结构负责承托负载。

**验证方法**　改变负载和手柄运动，记录姿态与电流。再检查停驱后的相机偏转，以及竖装时相机和托架是否相撞。

### T05 · ARC D1 · 开发复评

| 初步得分 | 工况通过 | 整机验收 |
| --- | --- | --- |
| 52/100 | 10/20（50%） | 未通过 |

有 9 个工况出现停驱后相机偏转过大的问题。竖装时相机与托架发生干涉。复评对象是仿真测试架和等效负载，不是外观图中的成品，也不是独立盲测。

<details>
<summary>English · Three-axis camera gimbal</summary>

**Brief**　Keep a handheld camera steady. Support the payload when the camera changes, the mount rotates to portrait or the drive shuts down.

**Design**　Integrate the camera mount, three axes and drive board. Sensors feed angles to the controller, motors correct the pose and the structure carries the payload.

**Verification**　Vary the payload and grip motion while recording pose and current. Check drift after shutdown and mechanical interference in portrait orientation.

Nine scenarios showed excessive drift after shutdown. The portrait mount also collided with the camera. This retrospective review covered the simulated rig and load, not the pictured concept or an independent trial.

</details>

---

[← 案例库](../README.md)　 /　 [家居与家电](home.md) ← 上一领域　 /　 下一领域 → [具身机器人](robotics.md)
