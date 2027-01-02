# 海边小镇 · 外景初版

[坐标与改动](changes.csv) · [建筑编号与门位](buildings.csv) · [地标与商店](landmarks.csv)

[地图与美术说明](https://github.com/yiyousiow000814/little-leaf/tree/734f7b8322ff304c3e07448e7363a68667cadb45/docs/design/world/codex/海边小镇)来自 #740 的 734f7b83。以下是 Godot 4.6.3 Forward+ 实拍。对照[本作十张画风基准](https://github.com/yiyousiow000814/little-leaf/tree/734f7b8322ff304c3e07448e7363a68667cadb45/docs/design/world/looks/wardrobe)及涟涟、海螺的衣色，试用带色暗部、成片的日光与水面高光。没人出镜。全景边缘是这次地图裁切范围。

| 高处与街上 | 近景与对照 |
|---|---|
| 港口高处 | 海星石阶 |
| ![港口高处](Harbour.jpg) | ![海星石阶](Linen.jpg) |
| 栈桥日景 | 同机位入夜 |
| ![栈桥日景](Pier.jpg) | ![同机位入夜](Night.jpg) |
| 晒网场与船 | 渔网巷 |
| ![晒网场与船](Beach.jpg) | ![渔网巷](Workshop.jpg) |
| 开敞鱼市 | 冰台上的鱼 |
| ![开敞鱼市](Market.jpg) | ![冰台上的鱼](Fish.jpg) |
| 码头路商住 | 贝壳街 |
| ![码头路商住](Shutters.jpg) | ![贝壳街](Shell.jpg) |
| 从坡上往下 | 灯塔石阶 |
| ![从坡上往下](Stairs.jpg) | ![灯塔石阶](Rope.jpg) |
| 海边车站 | 沙堤公园 |
| ![海边车站](Station.jpg) | ![沙堤公园](Park.jpg) |
| 小潮灯塔 | 防波堤灯 |
| ![小潮灯塔](Tower.jpg) | ![防波堤灯](Beacon.jpg) |
| 接触不良的灯 | 同机位减光 |
| ![接触不良的灯](Weak.jpg) | ![同机位减光](WeakLow.jpg) |
| 坏灯与邻灯 | 维修过的底箍 |
| ![坏灯与邻灯](StreetNight.jpg) | ![维修过的底箍](Mended.jpg) |
| 石砌鱼池 | 池缘 |
| ![石砌鱼池](Basin.jpg) | ![池缘](Pond.jpg) |
| 河口 | 木栈桥夜间灯影 |
| ![河口](Mouth.jpg) | ![木栈桥夜间灯影](SeaLights.jpg) |
| 当前地图裁片 | 北坡与铁路 |
| ![当前地图裁片](Village.jpg) | ![北坡与铁路](North.jpg) |

## 海风留下的五处痕迹

按 [#740 补充的旧物清单](https://github.com/yiyousiow000814/little-leaf/blob/c87186fff66b94174cf01ce62ec9f98c0b795eed/docs/design/world/codex/共用/坏掉的东西.md) 更新。海边小镇在原有海岸、房屋和道路位置上补了以下细节。场景中没有文字提示。

| 位置 | 实景 | 细节 |
|---|---|---|
| 小潮灯塔旁 (6307.9,11694.8) | ![歪灯](Rust.jpg) | ![灯杆锈蚀](RustLow.jpg) |
| 同一盏灯入夜依然亮 | ![夜景](RustNight.jpg) | 约 6.5° 向陆地倾斜，保留原灯座与实际发光点 |
| 晒网场 (6567.1,11443.3) | ![剪开的网](TornNet.jpg) | 剪口纵剖面有 0.98 × 2.02 米净空 |
| 鱼市附近 (6515.8,11451.5) | ![三层旧漆](Patch.jpg) | ![拆桨](Stern.jpg) |
| 旧船棚 16129 | ![断梁及船架](Shed.jpg) | ![铁皮](ShedHigh.jpg) |
| 海边诊所附近 (6342.4,11227.7) | ![坏铰链](Cord.jpg) | ![红绳](Cord2.jpg) |

待修船离清单约点 2.84 米，距道路至少 5.44 米。棚屋按原建筑编号替换，中心与清单提示相差 0.36 米。铁皮沿屋脊转动，能跟随整栋房屋移动。桶盖的绳结和坏铰链是静态造型，暂时没有响声。

## 生活痕迹

126 盏路灯中 120 盏普通，1 盏倾斜但能亮，2 盏修过，2 盏间歇变暗，1 盏熄灭。坏灯留在栈桥外端，修过的灯能看到底箍，另两盏灯以不同间隔缓慢暗下再恢复，灯罩和地上光斑同步。状态固定在这几个地点，尚无维修玩法。夜海灯影按周围常亮灯近似，未模拟建筑完整倒影。门窗用船漆，局部窗板有补条，24 艘船与邻近沿街住家配色。

## 范围与核查

- 1,152 条建筑记录中有 1,148 个单独可搬的建筑根节点，另外 4 栋为站场构件。70 条道路、6,320 个物件点、2,061 条线记录和 20 项指定造型均有对应处理。3 条航线仅保存数据。另按过街表补了 15 处过街。地图位置留在原处。
- 1,752 棵野树、772 个种植点与 12 棵补植松树。24 棵边界外野树按原海拔补地形。44 个小庭院池按独立水平水面和砌岸处理。两条石阶共 158 级。
- 按港口高屋及商住设计处理 481 栋立面的层数和总高，首层、门和占地保持原位。变更表含地图需复核项与仅影响 3D 表现的细节。文字列出的 47 处设施尚无逐一对应编号，不能由 34 条具名地标单独证明 47 处全部验收。
- 尚需复核坡上庭院 (6811.3,11416.6) 的大高差、部分树篱和栅栏碰到步道路边、(6840.96,11383.09) 两片标线约 8 毫米下沉以及 (5812.4,10975.4) 过街末端超出裁片约 0.7 米。画面是外景预览，未做室内、角色、交通仿真或全镇碰撞验收。

## 重现

使用 #740 对应版本解出的海边小镇文件夹作为 D，保留同层共用资料。使用原工程 Python 环境与 Godot 4.6.3。设置 CAFE_OUT 为输出目录。

```powershell
python tools/town/bake_coast.py $D
python tools/town/audit.py $D game/town/coast docs/design/godot3d/coast
godot --headless --path game --script ../tools/town/probe.gd -- --coast
godot --path game --fixed-fps 30 --resolution 1360x850 res://town/coast.tscn -- --photos
godot --path game --fixed-fps 30 --resolution 1360x850 --script ../tools/town/lamps.gd
```
