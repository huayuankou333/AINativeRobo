# NL2Product · 产品案例库

**8 个产品领域，13 个案例。** 从产品需求出发，查看结构与控制设计，再看怎样检查整机。有仿真记录的案例单列初步分、工况通过率和整机结论；概念设计不计分。外观图不是样机照片，也不是盲测交付物。

## 浏览案例

下载 [showcase 分支](https://github.com/huayuankou333/AINativeRobo/archive/refs/heads/showcase.zip) 并解压，双击 `index.html`。无需安装依赖。点击领域进入第一个案例，顶部可切换同领域的其他产品。使用 `/` 搜索，按 `Esc` 退出搜索或图片放大。中英文均可从卡片直接跳转到详情。

| 领域 | 案例 |
| --- | --- |
| 家居与家电 | MORA 半自动咖啡机 · HALO 配重工作灯 |
| 个人与户外电子 | ROAM 离线导航器 · ECHO 便携蓝牙音箱 · ARC 三轴相机稳定器 |
| 具身机器人 | TALO 移动操作机器人 |
| 科研仪器 | LUMA 光学检测台 · VENTO 桌面风洞 · FLEX 三点弯曲试验机 |
| 工业装备 | KERN 桌面数控铣床 |
| 车辆与交通 | SONA 电动多用途车 |
| 动力系统 | AXON 民航涡扇发动机 |
| 航空航天 | NOVA 民用运载火箭 |

## 维护

- `catalog.js` 中的 `domains` 定义领域顺序，`products` 中该领域的第一件产品作为封面。新增产品时提供中英文名称、需求、设计、验证方法，以及 `assets/<id>.webp` 与 `assets/<id>-detail.webp` 两张透明图。
- `trials` 仅记录经过核对的历史摘要。ROAM 是一次受控架构独立试次，ECHO 是固定硬件联调，ARC 是事后开发复评。三者不是同一批独立盲测，不做横向排名。不要把私测场景、参考解、原始日志或凭证放进展示分支。
- `index.html` 是静态站点入口；可将 `showcase` 根目录作为 Pages 来源，不需要服务器端重写。`#domains` 查看领域，`#cases` 查看所有案例，`?lang=en#domain/science/vento` 直达英文风洞页。
- 产品图与内容复用本项目 [NJU-LINK 概念站](https://nju-link.github.io/AINativeRobo/?lang=zh) 的原创素材及历史演示。字体：[Manrope](assets/manrope.LICENSE.txt) 和 [Space Grotesk](assets/space.LICENSE.txt)。
