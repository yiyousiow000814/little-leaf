# 非巴士车辆重建进度

[逐款清单](vehicles.csv)以 #740 b88a68fa5 和 road109 的 93 款非巴士车型为准。已有旧模型、已放置、重建初版、实际驾驶验收是不同的进度。16 款巴士不参与。原有车身拉伸试验未接入。

## 第一批 4 款

星川厢式货车 g_xing、长桥镇吊臂货车 g_qiao、樱花小镇配送车 g_ying、千层湾消防车 f_cen 均从空场景在 Blender 内生成。保留原车轴和号牌基准，使用新的驾驶室、车架、车轮、灯具、座椅、仪表、货厢及设备。共用平头驾驶室的结构，分车型调整比例、弧度和装备，按用户指示取消短凸车头。车身装饰为本次设计，尚未通过美术验收。

前三款原来有 6、8、1 个街面位置。f_cen 仅在展示场。检查为 Godot 展示场的真实网格和材质，未验证全部街面停车位。旧的位置清单不代表驾驶、进出、交互或角色骨架适配。玻璃反光、仪表、后视镜和装备现为静态表现。需补驾驶员坐姿、方向盘握持、眼点、头顶与膝部净空、门扇开合、前轮转向扫掠和夜间动态检查。驾驶视角待 Claude 回复。另 89 款保留原实现。

## 如何复核

从仓库根目录运行。Blender 4.5.3 LTS、Godot 4.6.3、Python 需 numpy 和 meshoptimizer 0.2.30a0。构建器不导入旧网格。每款可编辑工程、原始缓存、相机位置和实拍保存在自选输出目录。游戏只读取 coachbuilt 下的缓存与转轴，余车继续读旧路径。

```powershell
$env:CAFE_OUT = Join-Path $HOME "TruckReview"
blender -b --factory-startup -t 5 --python-exit-code 1 --python tools/country/blender_trucks.py -- $env:CAFE_OUT
python tools/country/truck_lod.py $env:CAFE_OUT
python tools/country/check_trucks.py
godot --headless --path game --script ../tools/country/check_road_fleet.gd --quit-after 90
godot --path game --rendering-method forward_plus --resolution 960x600 --script ../tools/country/inspect_cars.gd -- after medium far front side rear driver seats inside left right wheel-check
godot --path game res://terrain/fleet/showroom.tscn
```

medium、far 在同一机位调整细节切换权重，供目测对照。wheel-check 只在检查时用亮色标记车轮，从前排左右座取三个转向角度，每隔三像素抽样。通过不证明所有方向无穿模。source 需要先按表内 Git 对象取出原 GLB 至输出目录 src/编号.glb，直接导入时玻璃可能不透明。不得将它标成 Blender 设计图，亦不用于材质验收。
