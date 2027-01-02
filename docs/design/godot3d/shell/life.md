# 贝壳岛 · 车流与天气

此页保留 e9c4311 的实测。请以[本轮双向出位与路缘复测](two-way.md)为准。原天气镜头可加 `--weather` 回看，使用当前版道路和跟车逻辑。

[道路同步](README.md) · [测试数据](life-check.json) · [场景](../../../../game/shell/life.tscn) · [复测步骤](#replay)

本次保留 #765 已调整的道路、六个车位和房屋坐标。八处格栅在运行时贴合坡面，地图平面位置不变。#740 无需同步本轮改动。

Godot 4.6.3 的独立评审场景长 3 分 52 秒。交通按 30 Hz 运行，日照和天气加速。各镜头在指定地点重新布车。路线和泊车动作预先计算，跟车、减速、让行与出位时机在运行时决定。按空格换镜头，R 切换雨天，T 恢复天气时间表。

| 时间 | 检查重点 |
| --- | --- |
| 00:00 至 00:36 | 日出、西口会车、支路右转和主路通行 |
| 00:36、00:57、01:17 | 三处驶入后倒出，先等来车经过 |
| 01:37、01:46、02:08、02:20 | 左转跟车、两处倒入车位、西口转弯 |
| 02:42、02:49、03:01 | 日落、夜间灯光、雨中会车 |
| 03:10、03:31、03:38 | 夜雨停车、排水格栅、雨停后路面变化 |

| 日出 | 支路转弯 |
| --- | --- |
| ![东岸](life-sunrise.jpg) | ![后车留距](life-turn.jpg) |
| **倒出车位** | **日落** |
| ![红车回正](life-reverse.jpg) | ![西岸](life-sunset.jpg) |
| **雨中会车** | **路沿排水** |
| ![夜间车灯](life-rain.jpg) | ![下坡积水](life-drain.jpg) |

## 实测范围

以每对相邻帧的车身轮廓计算扫过区域，逐段核对道路、车位通道、抬高的路缘石、分隔标线和同一时段的另一辆车。6,960 帧中车身最小间距 1.420 米，距路缘石最小 0.084 米，距分隔标线最小 0.217 米。四轮接地查询没有漏点。上述数字只对应这组路线和来车条件。

六处车位另测空路。与空路相比，出位前让行多等 94 或 110 帧。四处倒出换前进仍停 7 帧，两处前进换倒入停 15 帧。数据表中的 wait 和 hold 均按帧计，stone、line、edge、traffic 分别为路缘石、分隔标线、可通行面边界和其他测试车的最小净距，单位为米。各车型的五个数值依次对应 metrics。

灯光随时间与降雨变化。路面积水随降雨累积和消退，水纹按坡度、路缘方向和排水口位置移动。没有模拟地下管网、积水引起的轮胎打滑或洪涝。当前场景没有人物和过街事件。全图车道方向检查与贝壳岛的实车测试分别运行，尚未覆盖全地图任意随机车流。

<a id="replay"></a>
## 复测步骤

在仓库根目录使用 Godot 4.6.3 和 Forward+。先创建空的输出目录。复测使用当前分支提供的地图和模型，需要已有地图工具的 Python 环境。

```powershell
$env:CAFE_OUT = Join-Path $env:TEMP ("ShellLife-" + [guid]::NewGuid())
New-Item -Type Directory -Path $env:CAFE_OUT
godot --headless --path game --script res://traffic/test_lanes.gd
godot --path game --rendering-method forward_plus --resolution 1280x720 --fixed-fps 30 --disable-vsync res://shell/life.tscn -- --film
python tools/shell/check_life.py
godot --path game --rendering-method forward_plus --fixed-fps 30 res://shell/life.tscn -- --scout --solo
python tools/shell/check_life.py --solo
```

场景直接使用 junctions.json。只在路网或车辆参数改变后运行 `python tools/shell/island_routes.py` 重建路线。复测报告与逐帧轨迹在 CAFE_OUT 中，截图序列仅由录像模式生成。
