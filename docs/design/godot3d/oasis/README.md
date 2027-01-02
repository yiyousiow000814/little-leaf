# 沙漠绿洲 · 外景

[调整和坐标](changes.csv) · [548 条建筑](buildings.csv) · [地图地标](landmarks.csv)

来自 #740 c152484c。按地图原位保留 548 条建筑记录、127 条道路、858 条线、2,605 处物件，另有街景专表的两口井、两条石槽、两段共 246 米的石渠、81 块石板、68 张香料席和 11 段枝棚。已在 Godot 4.6.3 复看以下镜头。每米为一个世界单位。

| 城内俯视 | 南门 |
|---|---|
| ![](Sand.jpg) | ![](SouthGate.jpg) |
| 井旁广场 | 老井 |
| ![](Wells.jpg) | ![](Well.jpg) |
| 傍晚 | 新补的饮水骆驼 |
| ![](Dusk.jpg) | ![](Watering.jpg) |
| 驼队路 | 香料铺 |
| ![](Canal.jpg) | ![](Spices.jpg) |
| 香料街 | 晾毯枝棚 |
| ![](Shade.jpg) | ![](Market.jpg) |
| 地毯市集 | 入夜 |
| ![](Rugs.jpg) | ![](StreetNight.jpg) |
| 蓝顶集会堂 | 塔楼 |
| ![](Hall.jpg) | ![](Roof.jpg) |
| 环湖与果园 | 枣椰和菜畦 |
| ![](Garden.jpg) | ![](GardenPath.jpg) |
| 水边 | 住家巷 |
| ![](Lake.jpg) | ![](Lane.jpg) |
| 城南站场 | 车站 |
| ![](StationHigh.jpg) | ![](Station.jpg) |

## 枣园同角度复查

| 首轮 | 修正溪床和坡岸后 |
|---|---|
| ![](Dates-before.jpg) | ![](Dates.jpg) |

原有 6 米高度格、河道和路肩相叠，曾在果园里形成陡坎。现在按湖水位向溪流下游过渡，保留道路和建筑平面。环湖岔口另作局部平滑。没有改 #740 的原始高度图。

需要地图配合：集会堂和 108 号塔楼的原基脚各占到步道边缘约 0.13、0.53 平方米，保留原位置，门槛接步道。车站天桥、雨棚和灯具调整见表。说明的 43 项设施与地标表 26 行没有逐项对应表，需地图方核对口径。客栈出水口低于南段水渠，采用独立暗渠出水孔。

此版为外景，交通静态，车站隧道仅有洞口。枣椰园按地块细化，额外增加井边乔木和饮水骆驼。尚未逐门验证通行，也没有加人物或室内。

## 运行

以 game 打开 res://town/oasis.tscn。右键转向、WASD 移动、空格上升、Ctrl 下降、Tab 切换镜头。D 为上述版本的 docs/design/world/codex/沙漠绿洲。依赖同[小叶镇](../leaf/README.md)。

```powershell
python tools/town/bake_oasis.py $D
python tools/town/audit.py $D game/town/oasis docs/design/godot3d/oasis
godot --headless --path game --script "$PWD/tools/town/probe.gd" -- --oasis
```
