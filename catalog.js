// The domain order and the first case in each domain determine the cover grid.
const domains = {
  home: ['家居与家电', 'Home & appliances'],
  personal: ['个人与户外电子', 'Personal & outdoor electronics'],
  robotics: ['具身机器人', 'Embodied robotics'],
  science: ['科研仪器', 'Scientific instruments'],
  industry: ['工业装备', 'Industrial equipment'],
  transport: ['车辆与交通', 'Vehicles & transport'],
  power: ['动力系统', 'Power systems'],
  aerospace: ['航空航天', 'Aerospace'],
};
const products = [
  {
    id: 'mora',
    type: 'home',
    name: ['半自动咖啡机', 'Compact espresso machine'],
    brief: [
      '在狭小的厨房台面上连续制作两杯浓缩咖啡。设备应清楚提示何时可以萃取，在水箱缺水时停泵。',
      'Brew two consecutive espresso shots on a compact counter. Show when the machine is ready and stop the pump if the tank runs dry.',
    ],
    design: [
      '把水路、加热组件和压力表收进紧凑的机身。按键分别反馈预热、就绪与萃取状态，蒸汽旋钮与冲煮操作分开。',
      'Package the water path, heater and pressure gauge in a compact body. Lit controls distinguish warm-up, ready and brewing states, separate from the steam dial.',
    ],
    check: [
      '固定粉量和研磨条件，记录连续两杯的出液量、温度变化和等待时间。取走水箱时，检查设备能否停泵并让人看懂原因。',
      'Hold dose and grind constant. Compare output mass, temperature profiles and wait time for consecutive shots. Remove the tank to check pump cutoff and the warning shown to the user.',
    ],
  },
  {
    id: 'halo',
    type: 'home',
    name: ['配重工作灯', 'Counterbalanced task light'],
    brief: [
      '使用者能单手调节灯头位置，松手后灯头保持不动。旋钮可以连续调光，工作区不能被灯臂遮住。',
      'A user must be able to position the lamp with one hand and have it stay put. A dial adjusts brightness continuously without the arm shadowing the work area.',
    ],
    design: [
      '用平行连杆和配重平衡灯头，底座旋钮负责调光。宽面扩散罩把光铺在工作区，减少手和工具压在零件上的阴影。',
      'A counterweight and parallel links balance the head. A dial in the base controls brightness. A broad diffuser softens shadows cast by hands and tools.',
    ],
    check: [
      '把灯头移到不同高度和伸展位置，松手后记录下沉量；再把工具放回桌面，比较工作区亮度、遮挡和眩光。',
      'Move the head to different heights and reaches. Record drift after release, then put the tools back and compare illumination, shadows and glare across the work area.',
    ],
  },
  {
    id: 'roam',
    type: 'personal',
    name: ['离线导航器', 'Offline trail navigator'],
    brief: [
      '徒步者在没有网络的山路上标记营地。关机再开机后，设备要能读回营地坐标，给出返程距离和方向。',
      'A hiker marks a campsite without a network connection. After a restart, the navigator must recall the coordinates and show the distance and bearing back.',
    ],
    design: [
      '按键触发固件检查卫星定位，写入非易失存储器，再用屏幕和振动确认。重启后，用新的定位数据计算返程距离和方位。',
      'A button press triggers a position check and a write to nonvolatile memory. The screen and vibration motor confirm the save. On restart, a fresh fix determines the bearing and distance.',
    ],
    check: [
      '保持固件不变，分别断开卫星接收线路和振动回路。前者应改变定位状态，后者要从负载电流判断是否仍有振动。',
      'Keep the firmware fixed and disconnect either the receiver or the vibration motor. Check the positioning status in the first test and the motor current in the second.',
    ],
  },
  {
    id: 'echo',
    type: 'personal',
    name: ['便携蓝牙音箱', 'Portable Bluetooth speaker'],
    brief: [
      '两个人轮流用手机播放音乐。手机主动暂停后，按一下音箱中键应该续播；网络卡顿时，同一个按键应该暂停播放。',
      'Two people take turns playing music. After a phone pauses playback, the speaker button should resume it. During buffering, that same button should pause playback.',
    ],
    design: [
      '复用已有主板、外壳和线束。控制核心结合手机回执、音频状态和按键输入决定是否启用功放，并在电压过低时关闭输出。',
      'On a fixed board and harness, control software combines phone acknowledgements, audio state and button inputs to gate the amplifier. Low supply voltage must shut the output down.',
    ],
    check: [
      '分别保留和丢弃手机的暂停通知，重放相同按键操作。同时核对控制命令、功放使能和音圈电流。',
      'Repeat the same button sequence with and without the pause notification. Compare the command, amplifier enable signal and speaker coil current.',
    ],
  },
  {
    id: 'arc',
    type: 'personal',
    name: ['三轴相机稳定器', 'Three-axis camera gimbal'],
    brief: [
      '手持拍摄时，云台要抵消手部晃动。更换相机、切换横竖构图或停止驱动时，相机都应有稳定的支撑。',
      'Keep a handheld camera steady. Support the payload when the camera changes, the mount rotates to portrait or the drive shuts down.',
    ],
    design: [
      '把相机支架、三个转轴和驱动板放在同一个装配中。传感器向控制器反馈角度，电机修正姿态，机械结构负责承托负载。',
      'Integrate the camera mount, three axes and drive board. Sensors feed angles to the controller, motors correct the pose and the structure carries the payload.',
    ],
    check: [
      '改变负载和手柄运动，记录姿态与电流。再检查停驱后的相机偏转，以及竖装时相机和托架是否相撞。',
      'Vary the payload and grip motion while recording pose and current. Check drift after shutdown and mechanical interference in portrait orientation.',
    ],
  },
  {
    id: 'talo',
    type: 'robotics',
    name: ['移动操作机器人', 'Mobile manipulator'],
    brief: [
      '在仓库中收到取件指令后，机器人应前往指定货架，抓取周转盒并送到交接点。有人靠近时要暂停。',
      'On request, the robot should travel to a shelf, pick up a tote and deliver it to a handoff point. It must pause when a person approaches.',
    ],
    design: [
      '底盘负责移动，腕部相机辅助夹爪对准周转盒。机械臂和底盘共用作业状态，操作员可在机身上暂停或确认恢复。',
      'A wheeled base carries a camera-guided arm. The base and gripper share a job state, and a physical control lets an operator pause or confirm a restart.',
    ],
    check: [
      '改变货架位置与周转盒朝向，检查抓取和交付。模拟行人靠近，检查暂停与恢复；再遮挡目标或中断抓取，确认机器人不会误报完成。',
      'Vary shelf position and tote orientation. Simulate a pedestrian approaching and check the pause and restart. Hide the target or interrupt the grasp and check for false delivery reports.',
    ],
  },
  {
    id: 'luma',
    type: 'science',
    name: ['光学检测台', 'Optical inspection station'],
    brief: [
      '检测台应能定位金属表面的细微划痕，允许操作者切换照明方向，并在屏幕上查看同一位置的放大画面。',
      'The station should reveal fine scratches on metal. Operators must be able to change the direction of light and inspect a magnified view of the same spot.',
    ],
    design: [
      '用双轴载台定位样片，镜头保持固定。环形光源可以分区点亮，便于从多个方向观察同一处表面。',
      'A two-axis stage positions the sample under a fixed lens. Independently controlled segments of the ring light illuminate the same patch from different directions.',
    ],
    check: [
      '用已标记的标准样片核对定位与识别结果。切换照明方向，检查画面是否仍对准同一处，记录漏检和误报。',
      'Use marked reference samples to verify positioning and detection. Switch illumination and check image registration, missed defects and false positives.',
    ],
  },
  {
    id: 'vento',
    type: 'science',
    name: ['桌面风洞', 'Benchtop wind tunnel'],
    brief: [
      '使用者可设定风速、调整机翼角度，并在同一界面读取实际风速、角度与升力。',
      'Users must be able to set airspeed, adjust wing angle and read measured speed, angle and lift on the same display.',
    ],
    design: [
      '透明测试段内装一片可转动的翼型。支架连接测力元件，风机与风速探头配合调速，让不同角度的读数可以相互比较。',
      'A pivoting airfoil sits inside a clear test section. Its mount links to a force sensor. A probe and fan controller keep airspeed comparable across angles.',
    ],
    check: [
      '用独立仪表核对风速，把翼型支架上的测力元件调零。逐档改变角度，核对屏幕和导出记录中的三项读数。',
      'Check airspeed with an independent instrument and zero the force sensor. Step through the angles and compare all three readings on screen with the exported record.',
    ],
  },
  {
    id: 'flex',
    type: 'science',
    name: ['三点弯曲试验机', 'Three-point bend tester'],
    brief: [
      '设备应能夹放不同长度的试样，以设定速度施加载荷，并同步记录载荷与挠度。',
      'The tester should accept samples of different lengths, move the loading head at a selected speed and record force and deflection together.',
    ],
    design: [
      '两只滚轮支撑试样，中央压头逐步施力。测力元件与位移传感器同步记录，支座的间距可以按试样长度调整。',
      'Two rollers support the specimen while a central nose applies force. Synchronized sensors capture load and deflection. The support span adjusts to the specimen length.',
    ],
    check: [
      '用参考测力计和位移计核对读数，重复装夹同一试样。检查加载速度、数据同步和限位停机是否符合说明书。',
      'Compare readings with reference instruments and remount the same specimen. Check speed, timestamp alignment and travel-limit shutdown against the specification.',
    ],
  },
  {
    id: 'kern',
    type: 'industry',
    name: ['桌面数控铣床', 'Desktop CNC mill'],
    brief: [
      '操作者能在桌面设备上装夹小型零件，导入加工文件，预览行程。防护门未关好时不能启动。',
      'An operator should be able to clamp a small part, load a job and preview travel. The machine must not start with the guard open.',
    ],
    design: [
      '把主轴、三轴进给机构和夹具布置在封闭机身内。控制面板显示轴位置和门锁状态，急停按钮与常用旋钮分开。',
      'An enclosure surrounds the spindle, three-axis motion system and fixture. The panel shows axis positions and guard status, with the emergency stop separate from routine controls.',
    ],
    check: [
      '对照图纸检查样件尺寸与重复定位。用未关门、超行程和停电恢复场景检查联锁、告警与重新启动条件。',
      'Check the sample against its drawing and measure repeatability. Verify the guard interlock, travel warnings and restart behavior after power loss.',
    ],
  },
  {
    id: 'sona',
    type: 'transport',
    name: ['电动多用途车', 'Electric multipurpose vehicle'],
    brief: [
      '同一辆车应兼顾通勤与运货。第二排座椅可以收起，侧门在狭窄车位也能打开，驾驶员能看到车门和充电状态。',
      'The vehicle should carry passengers or cargo. Rear seats fold away, the side door opens in tight spaces, and the driver can see door and charging status.',
    ],
    design: [
      '协调地板下的电池、座椅折叠机构和滑门导轨。车门、座椅锁扣和充电口的状态传到仪表，提示驾驶员处理异常。',
      'Package the battery, folding seats and sliding-door tracks together. Route latch and charge-port signals to the instrument display so the driver can identify an incomplete action.',
    ],
    check: [
      '对比载人、载物两种布置的空间和运动干涉。检查门未关好、座椅未锁止和插枪充电时，仪表提示是否与实际状态一致。',
      'Check clearances in both seating and cargo layouts. Compare the dashboard with the physical state of an open door, an unlatched seat or a connected charging plug.',
    ],
  },
  {
    id: 'axon',
    type: 'power',
    name: ['民航涡扇发动机', 'Civil turbofan engine'],
    brief: [
      '作为独立交付的动力产品，发动机要与指定机型的安装和监测接口匹配，维护人员能接近日常检查点。',
      'As a standalone power unit, the engine must fit the specified aircraft interfaces and make routine inspection points accessible to maintenance staff.',
    ],
    design: [
      '在统一装配模型中规划外部附件、管线和检修区域。把状态提示与零部件标识对应，让维护人员能从提示找到检查位置。',
      'Plan external accessories, service lines and access zones in a shared assembly. Map status notifications to component identifiers so a technician can locate the right inspection point.',
    ],
    check: [
      '将外形与接口清单逐项比对，检查检修空间、部件标识和告警对应关系。这里仅展示概念，不涉及适航认定。',
      'Compare the assembly with the interface list and review access, part identification and warning labels. This concept makes no airworthiness claim.',
    ],
  },
  {
    id: 'nova',
    type: 'aerospace',
    name: ['民用运载火箭', 'Civil launch vehicle'],
    brief: [
      '为商业卫星运输任务定义一款运载产品。交付说明要清楚标明载荷适配范围、地面设备接口和各方交接条件。',
      'Define a launch vehicle for commercial satellites. The specification should state payload compatibility, ground equipment interfaces and handover requirements.',
    ],
    design: [
      '把整箭外形、载荷适配关系和地面保障设备纳入同一产品定义。不同配置共用一套部件标识和交付清单，方便团队核对。',
      'Describe the vehicle, payload compatibility and ground support interfaces in a single product definition. Shared part IDs and checklists make configuration changes traceable.',
    ],
    check: [
      '以说明书核对各配置的边界、接口文件与交付清单是否一致。这是远期应用设想，不代表已经完成飞行设计或验证。',
      'Review configuration boundaries, interface documentation and delivery records against the specification. This long-term concept does not represent flight design or qualification.',
    ],
  },
];

// Historical summaries only. Do not infer the score from the decorative renders.
const trials = {
  roam: {
    label: ['独立盲测', 'Independent trial'],
    code: 'T06 · ROAM-O1-001',
    score: 93,
    passed: 11,
    total: 11,
    pending: true,
    note: [
      '一次受控架构下的独立提交通过了全部机器工况，7/7 组负对照检出。工业设计人评还有 7 分待定，整机尚未放行。这里的外观和分解图是概念示意，不是该次提交的 CAD。',
      'One submission under a fixed architecture passed the machine scenarios. All 7/7 negative controls were detected. Seven industrial design points and engineering sign-off remain open. The illustrations are not the submitted CAD.',
    ],
  },
  echo: {
    label: ['开发联调', 'Integration study'],
    code: 'T03.03 · ECHO',
    score: 61,
    passed: 12,
    total: 13,
    note: [
      '手机暂停通知丢失后，按一次中键没能恢复播放。这一必过项失败，另有 36 分未验证。结果来自固定硬件上的联合仿真，不是独立盲测。',
      'A missed pause notification prevented one-press resume, a mandatory behavior. Another 36 points were not assessed. This was a fixed-hardware simulation, not an independent trial.',
    ],
  },
  arc: {
    label: ['开发复评', 'Development review'],
    code: 'T05 · ARC D1',
    score: 52,
    passed: 10,
    total: 20,
    note: [
      '有 9 个工况出现停驱后相机偏转过大的问题。竖装时相机与托架发生干涉。复评对象是仿真测试架和等效负载，不是外观图中的成品，也不是独立盲测。',
      'Nine scenarios showed excessive drift after shutdown. The portrait mount also collided with the camera. This retrospective review covered the simulated rig and load, not the pictured concept or an independent trial.',
    ],
  },
};

// Shared with the offline and GitHub Markdown exporter.
if (typeof module !== 'undefined') module.exports = { domains, products, trials };
