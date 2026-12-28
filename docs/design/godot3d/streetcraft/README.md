# 四城街面 · Godot 实拍

[地区导航](../regions.md) · [樱花小镇](#cherry) · [枫林城](#maple) · [白鹤城](#crane) · [灯河港](#fogport)

从同一条街、同一高度看建筑。左图为 #765 的 `0a138b43`，右图为本轮。沿用 #740 的地图和外景设计，保留原有的房屋平面、标高、门向和道路。无需地图改线。图中没有人物，未制作室内。

四城共 6,457 条建筑记录。2,888 栋的建筑网格有变化，坐标表列出编号、地图米制坐标和变化的模型分组。树木及公共材质会覆盖更多画面。四城 4,949 个有门口坐标的点未检出地面高过底层 10 厘米以上的情况。这项筛查不涵盖角色碰撞、所有店铺通行或不同硬件上的帧率。

复拍使用 Godot 4.6.3 Forward+，1360 × 850。以樱花小镇为例，在仓库根目录设置 CAFE_OUT 后运行 `godot --path game --rendering-method forward_plus --fixed-fps 30 --resolution 1360x850 res://town/cherry.tscn -- --photos`。五月对比图使用 `--month=5` 与 Walk 同机位。

<a id="cherry"></a>

## 樱花小镇

樱花街的树冠分出细枝和透光花簇。树池沿实际铺面取高，避开路缘和陡坡。四月与五月用同一条街比较花期。

[变化坐标 · 337 栋，另有 136 个树池](cherry.csv) · [全景和街景](../cherry/README.md)

| 修改前 | 修改后 |
|---|---|
| ![Canopy 之前](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0a138b437ac93519bfa9a676a86dd06ea2086865/docs/design/godot3d/cherry/Canopy.jpg) | ![Canopy 现在](../cherry/Canopy.jpg) |
| ![Walk 之前](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0a138b437ac93519bfa9a676a86dd06ea2086865/docs/design/godot3d/cherry/Walk.jpg) | ![Walk 现在](../cherry/Walk.jpg) |
| ![May 之前](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0a138b437ac93519bfa9a676a86dd06ea2086865/docs/design/godot3d/cherry/May.jpg) | ![May 现在](../cherry/May.jpg) |
| ![Nest 之前](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0a138b437ac93519bfa9a676a86dd06ea2086865/docs/design/godot3d/cherry/Nest.jpg) | ![Nest 现在](../cherry/Nest.jpg) |
| ![TeaNight 之前](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0a138b437ac93519bfa9a676a86dd06ea2086865/docs/design/godot3d/cherry/TeaNight.jpg) | ![TeaNight 现在](../cherry/TeaNight.jpg) |

<a id="maple"></a>

## 枫林城

沿街织户有短染布帘、挂杆、缝边和窗下花箱。门帘跟着风晃动，顶部固定。

[变化坐标 · 1,249 栋](maple.csv) · [全景和街景](../maple/README.md)

| 修改前 | 修改后 |
|---|---|
| ![Shuttle 之前](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0a138b437ac93519bfa9a676a86dd06ea2086865/docs/design/godot3d/maple/Shuttle.jpg) | ![Shuttle 现在](../maple/Shuttle.jpg) |
| ![Worn 之前](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0a138b437ac93519bfa9a676a86dd06ea2086865/docs/design/godot3d/maple/Worn.jpg) | ![Worn 现在](../maple/Worn.jpg) |
| ![TempleStreet 之前](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0a138b437ac93519bfa9a676a86dd06ea2086865/docs/design/godot3d/maple/TempleStreet.jpg) | ![TempleStreet 现在](../maple/TempleStreet.jpg) |

<a id="crane"></a>

## 白鹤城

红门加了铁件和门钉，落脚台补上边梁。高门正面留空，低窗下方有木托与花草。

[变化坐标 · 606 栋](crane.csv) · [全景和街景](../crane/README.md)

| 修改前 | 修改后 |
|---|---|
| ![Salt 之前](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0a138b437ac93519bfa9a676a86dd06ea2086865/docs/design/godot3d/crane/Salt.jpg) | ![Salt 现在](../crane/Salt.jpg) |
| ![Porch 之前](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0a138b437ac93519bfa9a676a86dd06ea2086865/docs/design/godot3d/crane/Porch.jpg) | ![Porch 现在](../crane/Porch.jpg) |
| ![SaltDusk 之前](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0a138b437ac93519bfa9a676a86dd06ea2086865/docs/design/godot3d/crane/SaltDusk.jpg) | ![SaltDusk 现在](../crane/SaltDusk.jpg) |

<a id="fogport"></a>

## 灯河港

沿街窗框加深，部分窗户加了百叶、窗台和支架。收低灯窗亮度，保留各坡原有的玻璃颜色。

[变化坐标 · 696 栋](fogport.csv) · [全景和街景](../fogport/README.md)

| 修改前 | 修改后 |
|---|---|
| ![Glass 之前](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0a138b437ac93519bfa9a676a86dd06ea2086865/docs/design/godot3d/fogport/Glass.jpg) | ![Glass 现在](../fogport/Glass.jpg) |
| ![View 之前](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0a138b437ac93519bfa9a676a86dd06ea2086865/docs/design/godot3d/fogport/View.jpg) | ![View 现在](../fogport/View.jpg) |
| ![BeamNight 之前](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0a138b437ac93519bfa9a676a86dd06ea2086865/docs/design/godot3d/fogport/BeamNight.jpg) | ![BeamNight 现在](../fogport/BeamNight.jpg) |
