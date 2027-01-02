# 贝壳岛 · 车位坡道与轮胎接地

[五批实景对照](island-review.md) · [车辆对照](#cars) · [复测](#qa)

基于 #765 的 1b41e56，沿用[道路核对](surface.md)中的 #740 地图版本。道路、路缘、人行道和六个车位的平面位置未改。未写回地图分支或世界高度图。

## 六个车位

坐标为车位中心，X 向东、Y 向南，单位米。各行链接为 Godot 录制原帧。每个车位有两段，第一段记录入位和沿原方向离开，第二段从停稳状态开始，等来车通过后往反方向走。

| 实拍 | X, Y | 原最大坡度 | 现最大坡度 | 入位 | 反向驶离 |
|---|---|---:|---:|---:|---:|
| [B1](parking-grade/b1.jpg) | 5869.65, 15950.17 | 5.41% | 5.41% | 00:00 | 00:21 |
| [B2](parking-grade/b2.jpg) | 5973.33, 15926.76 | 6.46% | 6.46% | 00:38 | 00:59 |
| [B3](parking-grade/b3.jpg) | 5843.22, 15873.00 | 5.44% | 4.35% | 01:16 | 01:37 |
| [B4](parking-grade/b4.jpg) | 5844.97, 15854.06 | 12.59% | 9.86% | 01:55 | 02:15 |
| [B5](parking-grade/b5.jpg) | 5842.05, 15847.03 | 8.86% | 6.72% | 02:29 | 02:49 |
| [B6](parking-grade/b6.jpg) | 5837.04, 15828.66 | 18.25% | 9.90% | 03:03 | 03:24 |

B3–B6 的长坡按两侧各自接到路边的高度分配落差。坡顶接平车位，坡脚接顺车道。沿行驶方向每 5 厘米、横向每 10 厘米测量成品铺装，覆盖宽 2.20 米，按 0.50 米距离计算纵坡。共 10,626 个采样点，缺口 0，最大相邻高差 7.97 毫米。原限制仍为坡度小于 12%、相邻高差小于 20 毫米。

<a id="cars"></a>
## 静态车辆

| 调整前 | 调整后 |
|---|---|
| ![货车后轮悬空](parking-grade/parcel-before.jpg) | ![轮下土面与胎底相接](parking-grade/parcel-after.jpg) |
| ![皮卡车头伸上人行道](parking-grade/harvest-before.jpg) | ![皮卡退出人行道](parking-grade/harvest-after.jpg) |

给地图维护者的变动只有一处。运水果的皮卡（car2，Harvest）沿原车轴后退 1.32 米，从 (5719.10, 15930.50) 到 (5718.02736, 15931.26931)，方向保持 5.661 弧度。含后视镜的车身外轮廓距人行道约 0.40 米，仍在同一地块。请按原坐标查重。

货车 Parcel 位于 (5870.4, 15841.0)，水平位置未变。院子内按轮胎底面局部修整土面，保留修整前车身基准高度。铺砖处按完成面调整停车高度。验证使用实际铺装三角面，并对土面检查两种网格对角线。45 辆车共 180 条轮胎，逐轮最近点有符号间隙为 −3.80 至 +1.87 毫米，负值表示压入。此前记录的是地面与车身基准高度之差，按这一指标本次为 −6.01 至 +3.81 毫米以内，保留 ±12 毫米限制。

<a id="qa"></a>
## 复测

空路与有来车各 12 段，全部驶离并进入目标车道。有来车实录共 6,690 帧、65,400 次轮下探测，未漏检。逐帧车身距路缘最少 8.39 厘米，距对方车辆最少 96.16 厘米。另测 76 栋建筑门口和通行、14 个过街端点、三间店及样板住宅。

在仓库根目录执行，使用 Godot 4.6.3 和项目的地图构建依赖。录帧目录应为空。

```powershell
$env:CAFE_OUT = "$PWD/output/shell-parking"
New-Item -ItemType Directory -Force -Path $env:CAFE_OUT
python tools/shell/check_village.py
python tools/shell/check_access.py
python tools/shell/check_cars.py
python tools/shell/check_paving.py
python tools/shell/check_market_frontage.py
godot --path game --rendering-method forward_plus --resolution 1280x720 --fixed-fps 30 --disable-vsync res://shell/life.tscn -- --parking --scout --solo
python tools/shell/check_life.py --solo
godot --path game --rendering-method forward_plus --resolution 1280x720 --fixed-fps 30 --disable-vsync res://shell/life.tscn -- --parking --film
python tools/shell/check_life.py
```
