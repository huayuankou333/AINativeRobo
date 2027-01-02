# NL2Product · 产品案例库

[**下载完整交互网页（单个 HTML）**](https://github.com/huayuankou333/AINativeRobo/raw/refs/heads/showcase/gallery/NL2Product-Cases.html) · [源码 ZIP](https://github.com/huayuankou333/AINativeRobo/archive/refs/heads/showcase.zip) · [项目概览](https://nju-link.github.io/AINativeRobo/?lang=zh)

**8 个领域，13 个案例。点击卡片直接在 GitHub 查看。**

<!-- gallery -->
<table>
  <tr>
    <td width="25%"><a href="gallery/home.md"><img width="100%" src="gallery/covers/home.png" alt="01 · 家居与家电"></a></td>
    <td width="25%"><a href="gallery/personal.md"><img width="100%" src="gallery/covers/personal.png" alt="02 · 个人与户外电子"></a></td>
    <td width="25%"><a href="gallery/robotics.md"><img width="100%" src="gallery/covers/robotics.png" alt="03 · 具身机器人"></a></td>
    <td width="25%"><a href="gallery/science.md"><img width="100%" src="gallery/covers/science.png" alt="04 · 科研仪器"></a></td>
  </tr>
  <tr>
    <td width="25%"><a href="gallery/industry.md"><img width="100%" src="gallery/covers/industry.png" alt="05 · 工业装备"></a></td>
    <td width="25%"><a href="gallery/transport.md"><img width="100%" src="gallery/covers/transport.png" alt="06 · 车辆与交通"></a></td>
    <td width="25%"><a href="gallery/power.md"><img width="100%" src="gallery/covers/power.png" alt="07 · 动力系统"></a></td>
    <td width="25%"><a href="gallery/aerospace.md"><img width="100%" src="gallery/covers/aerospace.png" alt="08 · 航空航天"></a></td>
  </tr>
</table>
<!-- end gallery -->

用浏览器打开下载的 HTML 即可切换中英文、查看特写、搜索产品。按 `/` 搜索，按 `Esc` 关闭搜索或放大图。GitHub 文件预览本身不会运行网页脚本。

ROAM、ECHO、ARC 的详情页单列历史仿真记录，其他 10 个案例为概念设计。产品图为设计示意，不是样机照片。仿真不代替实物测试。

<details>
<summary>按名称查找</summary>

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

</details>

## 维护

- 调整内容后运行 `node tools/export.cjs`，同步生成离线单页和 GitHub 版案例介绍。更换领域封面时，同步更新 `gallery/covers/` 里的卡片截图。

- `catalog.js` 中的 `domains` 定义领域顺序，`products` 中该领域的第一件产品作为封面。新增产品时提供中英文名称、需求、设计、验证方法，以及 `assets/<id>.webp` 与 `assets/<id>-detail.webp` 两张透明图。
- `trials` 仅记录经过核对的历史摘要。ROAM 是一次受控架构独立试次，ECHO 是固定硬件联调，ARC 是事后开发复评。三者不是同一批独立盲测，不做横向排名。不要把私测场景、参考解、原始日志或凭证放进展示分支。
- `index.html` 是静态站点入口；可将 `showcase` 根目录作为 Pages 来源，不需要服务器端重写。`#domains` 查看领域，`#cases` 查看所有案例，`?lang=en#domain/science/vento` 直达英文风洞页。
- 产品图与内容复用本项目 [NJU-LINK 概念站](https://nju-link.github.io/AINativeRobo/?lang=zh) 的原创素材及历史演示。字体：[Manrope](assets/manrope.LICENSE.txt) 和 [Space Grotesk](assets/space.LICENSE.txt)。
