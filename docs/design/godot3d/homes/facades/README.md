# 六地住宅和店铺外观核对

按 [地图设计 #740](https://github.com/yiyousiow000814/little-leaf/pull/740) 的 `房子设计/房子` 和同级 `大房子.json` 核对 2,920 份设计。核对期间地图从 `ca22c245` 更新到 `8aae3d59`，雪山村庄复查采用更新后的停车平台。地图有 2,909 个主编号，森林小镇另有 11 个附楼，随车站、学校、诊所或食堂整组移动。白鹤城 7747、灯河港 7556 继续用原样板。另册 `大房子/` 的设计不计入本页。

## 街上看

Godot 4.6.3 兼容渲染，窗口 1056 × 594，视角 57°。20 组街景中每地选一处。左右机位相同，地面、室内和光线也在同期更新，不能把所有画面差异都归到房子上。

| 地方和编号 | 原场景 | 按图重做后 |
|---|---|---|
| [雪山村庄 2](snow.json) · 189 栋，174 处炉墙长凳和烟囱 | ![原雪檐和正面](snow2-old.jpg) | ![雪檐下的炉墙和长凳](snow2.jpg) |
| [森林小镇 8620](canopy.json) · 704 份，502 处廊 | ![原木屋](canopy8620-old.jpg) | ![悬廊和侧翼](canopy8620.jpg) |
| [红岩村 11763](kiln.json) · 83 栋 | ![原店面](kiln11763-old.jpg) | ![按跨度起拱和门边陶罐](kiln11763.jpg) |
| [热带岛屿 117](breeze.json) · 360 栋，4,857 片格窗、货台窗板和门帘 | ![原椰子铺](breeze117-old.jpg) | ![通风顶和推开的窗板](breeze117.jpg) |
| [白鹤城 4452](crane.json) · 842 栋，201 扇高门 | ![原高门](crane4452-old.jpg) | ![弯瓦顶、落脚台和风签](crane4452.jpg) |
| [灯河港 10767](fogport.json) · 742 栋，398 栋带灯窗 | ![原街面](fogport10767-old.jpg) | ![三面玻璃灯窗](fogport10767.jpg) |

## 两处屋顶穿插

白鹤城 4452 和 4453 的墙相距约 0.076 米，各自出檐 0.75 米。保留原墙、窗、檐口坡度和屋脊位置，在相邻墙之间分配余量，两边相遇处裁瓦、封边，留 3 毫米给地图坐标的浮点误差。读取导出三角面，按栋合并上部屋顶的水平投影，排除腰檐、同一栋的侧翼互叠和小于等于 0.00001 平方米的相交。重叠从 533 对降到 0 对，其中 4452 与 4453 从 16.089 平方米降到 0。这项检查也会计入原来上下错开的部分，不能据此认定原来有 533 对屋面在三维空间相撞。

雪山村庄的主屋和侧翼交接处，分开计算每片坡面的高度，只保留高处那一面。冰锥和封檐条只在外墙之外的露边生成。按导出三角形核对，冰锥顶点落入房屋轮廓的从 73 栋降到 0 栋，瓦片中心低于最高坡面 3 毫米以上的从 69 栋降到 0 栋。复拍 2588 的大屋和 2598 的客厅，天花板下的坡面和冰锥已消失。

| 同机位 | 裁切前 | 裁切后 |
|---|---|---|
| 白鹤城 4452 右侧 | ![相交的檐口](crane4452-overlap.jpg) | ![檐口分开](crane4452.jpg) |
| 雪山村庄 2588 | ![冰锥进入厨房](snow2588-overlap.jpg) | ![露出天花和吊灯](snow2588.jpg) |
| 雪山村庄 2598 | ![客厅内的屋面](snow2598-overlap.jpg) | ![客厅复拍](snow2598.jpg) |

雪山村庄 8138 门前的地表和车道曾穿出木廊。削低廊下地表，单独保留停车平台。修改前后 102 辆车的逐轮核对表一致，接地异常 0 辆，仍有 7 辆合坡超过 5%，其中 5 辆超过 15%。8132、缆车坡和两段上山路线共 1,368 个台阶测点没有异常，8132 进出口的最大级差 0.167 米。测试只覆盖这些线段的支撑面和净高。

## 复查

在仓库根目录用含 NumPy、Shapely 2.1、SciPy 和 Pillow 的制图环境运行。下列 `MAP` 指解出的 `docs/design/world/codex`，`OUT` 为单独的输出目录。重烘单地用 `python tools/town/regions.py MAP/白鹤城 houses`，雪山村庄用 `python tools/town/regions.py MAP/雪山村庄 earth streets houses`。

```text
python tools/town/check_city_homes.py MAP OUT/archive.json
python tools/town/check_city_eaves.py MAP
python tools/town/check_cliff_steps.py MAP snow
python tools/town/check_vehicles.py MAP OUT --only snow
```

[归档核对表](archive.json) 记录每地三角面数、主楼和附楼数。检查会解压所有房屋网格，核实主编号和一楼海拔，检查非有限数值。街景复拍设置 `TOWN=crane`、`SHOTS` 指向本页的 `crane.json`、`CAFE_OUT` 指向输出目录，启动 `godot --path game --rendering-method gl_compatibility res://look/review.tscn -- --photos --survey`。其他五地换用表内的同名机位文件。室内复拍把[室内机位](snow-inside.json)复制到 `CAFE_OUT/Walk/snow.json`，以 `tools/town/walk_interiors.gd` 为启动脚本，用户参数传 `snow`。

需继续目检的内容包括店铺招牌刻纹、破损痕迹和特殊建筑的局部细节。街景中有些窗内商品没有显示。这里没有逐户验收家具、楼梯、进门路线或夜间灯色，也没有做性能资格测试。
