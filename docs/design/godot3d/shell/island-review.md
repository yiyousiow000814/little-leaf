# 贝壳岛 · 五批实景对照与地图同步

[全项目](../README.md) · [后续车位坡度与轮胎修复](parking-grade.md) · [坐标变动](#sync) · [海岸](#coast) · [住宅外观](#front) · [室内](#rooms) · [三间店](#shops) · [风铃广场](#square) · [复测](#qa)

以 [#765 的 b45da5c](https://github.com/yiyousiow000814/little-leaf/commit/b45da5c53c0540ada341ff66cecdd95ede200711) 为调整前版本，场景提交为 [c33f2c3](https://github.com/yiyousiow000814/little-leaf/commit/c33f2c31c9e69924f34ff1cd4f3c0c326dc8fa8b)。以下是 Godot 4.6.3 实拍，左右机位与光照档相同。点击图片可看原图。

| 调整前 · b45da5c | 调整后 · c33f2c3 |
|---|---|
| ![全岛原貌](island-review/Island-before.jpg) | ![全岛现貌](island-review/Island-after.jpg) |

<a id="sync"></a>
## 给地图维护者

本轮按《贝壳岛完整清单》和随包广场边界、椰林点位、小物件清单制作。沿用[上轮道路核对](surface.md)的 #740 地图对照版本 eaf5225。地图分支本轮未改动。原有 17 处转角及两段短轴线由地图侧处理，请勿再把 3D 路缘套用到新版地图。

X 向东，Y 向南，单位米。先按现有记录查重，广场与椰树按下面的文件核对一次即可。

| 对象 | 原坐标 | 3D 使用的坐标 | 处理原因 |
|---|---|---|---|
| 2168 | 5909.2, 15916.6 | 原位 | 改为八柱开放风铃亭，入口对准小路 |
| 广场椰树 | 5900.3, 15925.1 | 5899.8, 15919.2 | 避开螺旋小路，已包含在新文件 |
| 椰树 | 5952.8, 15846.4 | 5950.6, 15847.8 | 对齐补充点位 |
| 补录椰树 | — | 5706, 15914.6 | 补足原有 90 棵 |
| 12162 门前垃圾桶 | 5840.6, 15820.6 | 5838.85, 15818.4 | 让出门口 |
| 17158 工具棚前桌椅 | 5807.1, 15985.4 | 5808.85, 15984.6 | 留出进棚路线 |
| 码头梯子 | 5769.1, 15800.2 | 5769.24, 15800.94 | 避开相邻木台 |
| 吊床支撑树 | — | 5934.59, 15952.30 和 5930.61, 15953.90 | 两端有承力点，属于吊床组合 |
| 水泵、桶、梯 | — | 5784.9, 15900.6 / 5784.96, 15901.05 / 5786.42, 15900.42 | 碎石院靠墙摆放 |

- [风铃广场平面数据](../../../../tools/shell/plans/square.json)包括边界、路面轮廓、中心线、九支灯柱、沙坑、秋千、晒盘、桌棚和七棵树。其中六棵为新增。以草坪代替原盐壳地，撤下旧的 36 个贝壳点和 (5914.4, 15918.8) 的旧风铃。亭基周围 4.3 米半径在游戏内整平到 6.79 米，平台为 6.99 米。主路入口接红砖小径，增加约 5.1 平方米的两侧收口。
- [野生椰树 685 个点](../../../../tools/shell/plans/grove.csv)与原有椰树分开统计。小物件清单中珊瑚合计 767，当前底图已有 797，保留已有点位，在码头周围另补 (5871.1, 15744.3)、(5870.6, 15745.4)、(5878.5, 15748)、(5879, 15746)。这些是海底物件。
- 码头旁 (5773, 15806) 半径 15 米内局部柔化硬直沙岸，未改共享高度图。仅将木台上的灯脚对齐到 2.11 米。五处平面位置保持 (5852.5, 15770)、(5770.8, 15806.1)、(5777.4, 15790.9)、(5871.4, 15782.3)、(5827.1, 15795.8)。
- 扣子坊院内小径依次经过 (5870, 15840)、(5871.7, 15836)、(5872, 15830)、(5872, 15824)、(5875.8, 15818.4)、(5879, 15814)，从第三点分支经 (5869, 15828) 至 (5865, 15827)。仅属院内铺装。
- 仅供对照的室内与活动物件。12102 收音机从 (5733.005, 15923.073) 移到 (5732.604, 15921.543)，12157 门垫内收约 17 厘米。12109 两只母鸡的移动起终点见 [hens](../../../../game/shell/homes.json)。这些无需作为固定地图点。

<a id="coast"></a>
## 01　海岸与公共设施 · 清单 1–8

补足东西两侧林带，685 棵中有 126 棵小树。两处公共停车场 (5704, 15870) 和 (5723, 15986) 各三普通位、一无障碍位，海边棚覆盖两格，南侧覆盖四格。另有四处住宅车棚。清理木台上的草，区分码头、回收站、井、蜂箱等物件。补了扣子坊晒贝院、水龙屋碎石地、12124 水池和菜畦。商店材质按编号选择。

| 调整前 · b45da5c | 调整后 · c33f2c3 |
|---|---|
| ![椰林原貌](island-review/orchard-before.jpg) | ![椰林现貌](island-review/orchard-after.jpg) |
| ![海边停车场原貌](island-review/north-before.jpg) | ![海边停车场现貌](island-review/north-after.jpg) |
| ![码头原貌](island-review/pier-before.jpg) | ![码头现貌](island-review/pier-after.jpg) |

<a id="front"></a>
## 02　住宅外观与材质 · 清单 9–14

[65 户外观分配](../../../../tools/shell/plans/fronts.json)含三户样板，保留房屋和入口位置。通过窗饰、门前用品与草檐变化区分住家。布、石灰墙、金属、陶瓷、旧漆和石面分别处理。

| 调整前 · b45da5c | 调整后 · c33f2c3 |
|---|---|
| ![北岸街坊原貌](island-review/street-before.jpg) | ![北岸街坊现貌](island-review/street-after.jpg) |

<a id="rooms"></a>
## 03　三间住家 · 清单 15–18

只调整 12102、12157、12109 的室内。露出梁和草顶，分开灯罩、辅助灯和家具风格，调整被褥和厨房用品。船工家潮水时刻数字为陈设。其余 62 户室内留待确认。

| 调整前 · b45da5c | 调整后 · c33f2c3 |
|---|---|
| ![老船工家原貌](island-review/boat0-before.jpg) | ![老船工家现貌](island-review/boat0-after.jpg) |
| ![七口之家原貌](island-review/family7-before.jpg) | ![七口之家现貌](island-review/family7-after.jpg) |
| ![老两口家原貌](island-review/garden2-before.jpg) | ![老两口家现貌](island-review/garden2-after.jpg) |

<a id="shops"></a>
## 04　三间店 · 清单 19–22

12108 恢复石墙木地板，细化罐子和货架。2324 调整铜罩、火山石和用餐陈设。2488 保留圆桌与大扣子，改善洗贝区、工具、围裙与草檐。扣子坊沿用 b45da5c 的已编译工坊几何，提取方式见 [workshop_source.py](../../../../tools/shell/workshop_source.py)。

| 调整前 · b45da5c | 调整后 · c33f2c3 |
|---|---|
| ![杂货铺原貌](island-review/grocer1-before.jpg) | ![杂货铺现貌](island-review/grocer1-after.jpg) |
| ![烤鱼小馆原貌](island-review/shop1-before.jpg) | ![烤鱼小馆现貌](island-review/shop1-after.jpg) |
| ![扣子坊原貌](island-review/shop16-before.jpg) | ![扣子坊现貌](island-review/shop16-after.jpg) |

<a id="square"></a>
## 05　风铃广场 · 清单 23

约 2785 平方米。沿 3.2 米宽的暖沙螺旋小路可进入风铃亭。草坪留出放风筝的位置，灯柱随夜色亮起。步行靠近时可触发贝壳碰撞声，间隔随阵风改变。

| 调整前 · b45da5c | 调整后 · c33f2c3 |
|---|---|
| ![广场全貌原貌](island-review/square-before.jpg) | ![广场全貌现貌](island-review/square-after.jpg) |
| ![风铃亭原貌](island-review/wind-before.jpg) | ![风铃亭现貌](island-review/wind-after.jpg) |

<a id="qa"></a>
## 实测与复现

- 入口及步行各 76/76，过街 14/14。三户室内、烤鱼小馆及扣子坊通过普通和加宽通行检查。杂货铺 2784 个网格点检查无失败。
- 道路、路缘、人行道、车位、提示砖、排水口、静态车位置与 b45da5c 一致。树干基点至通行保护区至少 2.30 米。
- [后续已修复并复测](parking-grade.md)。以下数据仅对应 b45da5c 与 c33f2c3，当时两项旧检查都失败。check_access 的 B4、B6 局部坡度为 12.59% 和 18.25%，门槛为 12%。check_cars 的静态车轮地面高度差范围为 −95.1 至 +39.0 毫米，门槛为 ±12 毫米。未放宽判定，未改动已确认的道路与停车动作。
- 场景源数据沿用原测绘文件 SHA-256 `16a9ba6151341a9023998bf475f9d007f278629b595ab64808bcecc2759e6aeb`，叠加本轮补充清单。直接运行已提交场景无需重新生成。

从仓库根目录执行。实拍使用 [66 个固定机位](../../../../tools/shell/island_views.json)，最后一行需可用图形环境。复现原版时可从本分支保留相机脚本和机位文件，切换到 b45da5c 的 game 目录，另设输出目录。

```powershell
python tools/shell/check_village.py
godot --headless --path game --script "$PWD/tools/shell/village_probe.gd"
godot --headless --path game --fixed-fps 60 --scene res://shell/island.tscn -- --check
godot --headless --path game --fixed-fps 60 --scene res://shell/island.tscn -- --crossings
$env:CAFE_OUT = "$PWD/output/shell-review"
$env:PASS_NAME = "after"
godot --path game --rendering-method forward_plus --fixed-fps 30 --script "$PWD/tools/shell/island_views.gd"
```
