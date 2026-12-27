# 贝壳岛 · 路口同步说明

[全项目](../README.md) · [西口](#west) · [中央街区](#centre) · [同步数据](#sync) · [实测与复现](#checks)

给 Claude 的地图更新说明。#765 已在 Godot 场景中替换两组路口。请在 #740 的工作副本中按下列坐标核对，保留其他区域的新改动。此分支未修改原始地图包。旧方案图、R3 及更早的环岛数据已过期。

<a id="west"></a>
## 西口 · 北路顺弯接东路

| 改前 · 28bebac | 改后 · 同机位 |
| --- | --- |
| ![原环岛和并排的出入口](west-before.jpg) | ![顺弯及南巷丁字口](west.jpg) |
| ![原南巷出口](tee-before.jpg) | ![新南巷让行线](tee.jpg) |

- 拆除 (5708.55, 15909.15) 的路中环岛、环行箭头和分叉口。花坛半径 1.93 米，移至外弯绿地 (5705.60, 15914.60)，不参与通车。北路 R19 顺弯接 R09。西口不提供原地掉头。
- R11 南巷接到 (5724.00, 15911.60)。原来两个锐角入口的冲突区重叠，改后只在南巷来车一侧让行。虚线沿弧长排布，穿过交叉口时断开。靠北的石砖和浅米白柏油之间有齐平石条。
- F1170 随北路路缘移位，F1371 调整降缘。保留 12101、12102、12113 建筑，西弯局部整平避开入户坡道。

<a id="centre"></a>
## 中央街区 · 分开十字口和丁字口

| 改前 · 28bebac | 改后 · 同机位 |
| --- | --- |
| ![旧路口间距](centre-before.jpg) | ![新路口间距](centre.jpg) |
| ![北侧旧院界](north-before.jpg) | ![退让的围栏和新弯道](north.jpg) |
| ![杂货铺旁旧灯柱](corner-before.jpg) | ![新灯位与店侧人行道](corner.jpg) |
| ![原车位接头](bay-before.jpg) | ![车位与路缘新接头](bay.jpg) |

- R11 和 R12 的交点从 (5845.85, 15895.3357) 移至 (5838.95656, 15898.15837)。R10 仍接 (5856, 15891)，中心直线间距从 11.04 米增至 18.49 米。南北巷各自对齐，主路中间留出完整虚线。R13 仍接码头路。
- 12116 旁两段围栏随弯道调整，索引 83、117。F1146、F1159 调整到北巷步道边缘。F1150 移至 (5860.72, 15893.89)，让出 12108 杂货铺店侧的窄段。F1154 等原先自动吸附到路缘的灯位以设施表为准。
- F1388、F1433 和 B08 随路缘调整。车位编号从零起算，B08 是六个住宅车位中的第三个。调整的是铺装与坡口，无新增、删除车位。76 栋房屋的门位与建筑数据保持不变。

<a id="sync"></a>
## 同步数据

依据 #740 的 `acaedd35b2c8ecb5a1949710016b54e875104659`，地图数据来自 `80975d587be927d02188cd4dca7614d6101b9d5d`，地图包 Git 对象为 `bd13447a19472c652ccc43a0710e1ac18320b4b0`。坐标单位为米，X 向东、Y 向南，Godot 为东、高、南。地块编号为局部索引，按类型和坐标复核。只处理游戏中的局部路面高程，勿重套海岸调整。

1. [轴线](axes.json) 和 [每米断面与轴线高程](width.csv) 用于定线。R19 从丁字口起的前 21 米做 6.84 米宽，R09 主路 6.96 米，码头路 8.56 米，普通支巷 6.20 米。断面取连通铺装总宽，路口的较大读数不能当作普通车道宽。
2. [铺装边界](paving.json) 和 [分材质边界](finish.json) 给出实际轮廓。east 是从丁字口到 R09 的短接段，两段建模留有重叠。[已拆点路网](network.json) 已将短接段截到 R09 起点并吸附，在 R09、R14 的交点拆成可连接的边。共 15 段，全部位于车行面内。turn 是东侧回车区，planter 仅作景观。
3. [建筑](buildings.json) · [车位](parking.json) · [坡口](ramps.json) · [车口剖面](drive-profile.json) · [院界](fence.json) · [店边移除物](clearance.json)。source 和 current 分别为地图原稿和游戏方案，取 current 替换对应对象。实际网格在 [island.bin](../../../../game/shell/island.bin)，读取见 [check_access.py](../../../../tools/shell/check_access.py)。
4. [路灯和标志](lamps.json) · [移动前后](furniture.csv) · [标线](paint.json)。移动表以地图原稿为起点，包含此前已做的调整，按绝对坐标更新一次。角度为弧度。标线跟随路面起伏，竖直抬高 5.5 毫米。

<a id="checks"></a>
## 实测与复现

[五组双车实测](driving.json) · [六处停车复测](parking-test.json) · [道路生成](../../../../tools/shell/frontage.py) · [标线生成](../../../../tools/shell/markings.py) · [车辆输入与验证](../../../../tools/shell/drive_test.py)

Godot 4.6.3 中按 30 Hz 驱动车辆，记录实际轨迹，逐帧用包含后视镜的车身包络检查相邻两帧扫过的范围。主片共 1,715 帧，车间最小间距 0.904 米，车身距抬高路沿最小 0.231 米，未丢失轮胎接地点。停车复测另算。测试是指定驾驶输入，不能证明任意车流均可自动避让。

| 片中时间 | 内容 |
| --- | --- |
| 00:00 | 西弯对向会车 |
| 00:11 | 南巷停车让行再左转 |
| 00:25 | 主路左转进入 R12 |
| 00:33 | R11 南口右转汇入 |
| 00:44 | 杂货铺旁让行后右转 |

[步道与标线检查](../../../../tools/shell/check_paving.py) 在两处局部范围扣除围栏与灯柱占地后，按半径 0.5 米检查连续性。西口 3 段、中央 5 段连通。149 块标线全部位于车行面内，距边界至少 0.34 米。Godot 另测 76 处入口、76 处进出和 14 个过街方向。

在仓库根目录运行，先完成 Godot 导入。将 godot 替换为本机可执行文件。--scout 改为 --film 可输出全部画面。

```powershell
$env:CAFE_OUT = "$PWD/QA3D/road-check"
python tools/shell/check_paving.py
python tools/shell/drive_test.py --district
$env:CAFE_OUT = "$PWD/QA3D/road-check/Streets/Pass"
godot --path game --rendering-method forward_plus --fixed-fps 30 res://shell/traffic_test.tscn -- --scout
$env:CAFE_OUT = "$PWD/QA3D/road-check"
python tools/shell/drive_test.py --district --verify
```
