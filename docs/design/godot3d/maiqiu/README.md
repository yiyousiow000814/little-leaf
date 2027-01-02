# 麦丘村外景

[返回总览](../README.md) · [正上方全区](Survey.jpg) · [建筑与设施坐标](inventory.csv) · [局部调整表](changes.csv) · [两处新增麦田的边界](fields.json) · [Godot 场景](../../../../game/wheat/village.tscn)

图中村庄范围从 (7050, 8286) 到 (7722, 8910)。使用本轮提供的《麦丘村_全部资料》，包内标注地图 #740 的 c227e35b31b490ea5413b52da610b104a50aabd4，版本 1798396234-9d62。保留房屋位置和道路中心线。新版地块已含两处麦田，按地块边界落地，不再额外叠加，风车脚下和住宅弯道共 7 个地块，保留通行空间。

![村庄及铁路全景](Village.jpg)

## 从街道看

| 主路 | 巷道 |
|---|---|
| ![主路](Main.jpg) | ![巷道](Lane.jpg) |
| ![麦丘小学](School.jpg) | ![杂货铺](Shop.jpg) |
| ![面疙瘩小馆](Diner.jpg) | ![农具修理铺](Repair.jpg) |
| ![石磨坊](Flour.jpg) | ![公共设施](Depot.jpg) |
| ![钟](Bell.jpg) | ![夜景](Night.jpg) |

## 麦田、菜园与村边

| 风车与公园 | 住宅间的田地 |
|---|---|
| ![风车](Mill.jpg) | ![弯道](Bend.jpg) |
| ![公园](Park.jpg) | ![出租菜园](Allotment.jpg) |
| ![西侧](West.jpg) | ![溪流](Brook.jpg) |
| ![果园](Orchard.jpg) | ![南侧](South.jpg) |
| ![铁路](Rail.jpg) | ![轨道](Tracks.jpg) |

[铁路边的公共空间](RailPark.jpg)

## 核对范围

- 110 条建筑记录中，村内 98 条，边缘 12 条。109 栋按编号挂载，可连同碰撞体一起移动和旋转。湖口天桥按公共设施处理。
- 31 条道路记录、32 块路面、333 块地、148 段围挡、310 棵树、两条铁路线、4 处公路桥和 4 处铁路桥。
- 4 处巴士站、2 处公共停车场共 16 个公共车位、27 盏路灯及 8 处地标。原始 1,451 个点位中保留两个人物记录作为资料，场景中不生成人物。
- 表中列明院门、门前地面、菜畦等局部处理。石磨坊侧梯处缩短树篱，补上挡土墙。调整仅应用于 3D，地图源文件未改。
- 检查包括资料与生成数据对照、麦田避让、整栋移动与旋转、固定机位及巡览实拍。车为静态陈设。本轮不含室内、交通模拟及整村性能验收。

## 复现

在仓库根目录使用 Godot 4.6.3。场景可独立打开，无需重新生成。

```powershell
godot --path game --rendering-method forward_plus res://wheat/village.tscn
godot --headless --path game --fixed-fps 60 --script "$PWD/tools/wheat/probe.gd"
```

按 Tab 切换机位，按住鼠标右键转动视角。WASD 移动，空格和 Ctrl 升降，Shift 加速，N 切换昼夜，T 推进或暂停时间。设定环境变量 CAFE_OUT 后可导出固定机位或巡览序列。

```powershell
$env:CAFE_OUT = "$PWD/maiqiu-review"
godot --path game --rendering-method forward_plus --fixed-fps 30 --disable-vsync --resolution 1440x900 res://wheat/village.tscn -- --photos
godot --path game --rendering-method forward_plus --fixed-fps 30 --disable-vsync --resolution 1440x900 res://wheat/village.tscn -- --tour
```

重新生成需 Python 3、NumPy、SciPy、Pillow 和 Shapely 2.1 以上。原始压缩包 SHA-256 为 `a7f1cfae22a94d847916cebad009f1ecf35bb16500befc22e640f50e253071d6`。

```powershell
python tools/wheat/bake.py "$env:MQZIP"
python tools/wheat/check.py "$env:MQZIP"
```
