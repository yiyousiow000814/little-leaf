# 小叶镇 · 外景实拍

按 #740 的 c152484c 核对。小叶镇地图版本 1798424951-bfc8。场景从游戏内的自由镜头观察，未放人物，室内留到后续制作。

[调整与坐标](changes.csv) · [建筑位置和门](buildings.csv) · [具名地标](landmarks.csv)

## 1　地形与道路

| 城心俯视 | 站前街路面 |
|---|---|
| ![](Town.jpg) | ![](Boulevard.jpg) |

按 6 米原始高程生成 1 米网格，路面按道路纵断面处理。共 409 条中心线、353 处过街、1,146 处雨水口。三处站台让出地面净空。河道通过桥下，码头系船柱和救生衣架按甲板高程摆放。两片不足 1 毫米宽的人行道边界碎面采样低于地面，最大 2 厘米，留项复查。

## 2　老街与车站

| 早市 | 老藤 |
|---|---|
| ![](Market.jpg) | ![](OldVine.jpg) |
| 修钟铺、花店、家具店 | 夜间 |
| ![](Shop.jpg) | ![](Night.jpg) |
| 匠人巷 | 入夜 |
| ![](Workshop.jpg) | ![](Lights.jpg) |
| 站前 | 钟楼 |
| ![](Station.jpg) | ![](Plaza.jpg) |

## 3　湖与河岸

| 公园 | 湖边 |
|---|---|
| ![](Lake.jpg) | ![](Willows.jpg) |
| 水车磨坊 | 码头 |
| ![](MillBank.jpg) | ![](Quay.jpg) |
| 学校 | 医院 |
| ![](SchoolGate.jpg) | ![](Hospital.jpg) |
| 镇公所 | 图书馆 |
| ![](Civic.jpg) | ![](Library.jpg) |

## 4　北边和西边

| 住宅区 | 街角 |
|---|---|
| ![](North.jpg) | ![](Lane.jpg) |

## 5　南岸和东货场

| 南岸 | 住家 |
|---|---|
| ![](South.jpg) | ![](SouthStreet.jpg) |
| 铁路与货场 | 小叶车站 |
| ![](Freight.jpg) | ![](Trains.jpg) |

## 检查记录

- 源表与输出核对了 2,185 条建筑记录（2,174 个建筑根节点和 11 个交通结构）、22,034 处小物件、4,627 段线状物、8,699 棵树和 442 处特殊植物。按编号移动建筑根节点，测试水车旋转和 626 个路灯位置。树冠和高度在缺失数据处按品种估算。
- 需要地图配合：说明提到 118 处设施，地标和店铺图层有 94 行，不能用行数证明覆盖 118 处。请提供对应 ID 或统计口径。限速牌清单多出 (8771,6709.2)、(9487.8,7104.4)、(8690.6,7906.4) 三处，场内跟随小物件图层的 102 处。两座天桥、东口雨棚、九处车库门与边界围栏见调整表。
- 当前是外景展示。车辆和交通灯为静态摆设，花店固定春季配色。尚未做开放世界碰撞、通行、动态车流或性能验收。抽查视角不覆盖每个门口。

## 运行与复核

Godot 4.6.3，使用项目 game 打开 res://town/leaf.tscn。鼠标右键转向，WASD 移动，空格升高，Ctrl 降低，Shift 加速。Tab 切视角，N 昼夜，T 时间流动。

以 Python 3、NumPy、SciPy、Shapely 2.1 和 Pillow 在仓库根目录复核。D 指向上述版本的 docs/design/world/codex/小叶镇。

```powershell
python tools/town/bake_town.py $D leaf
python tools/town/audit.py $D game/town/leaf docs/design/godot3d/leaf
godot --headless --path game --script "$PWD/tools/town/probe.gd"
$env:CAFE_OUT = "$PWD/LeafProof"
godot --path game --rendering-method forward_plus --fixed-fps 30 --resolution 1360x850 res://town/leaf.tscn -- --photos
```
