# 列车木作、灯光与沿线净空

对照 #740 `b88a68fa5e66f60bc5d0f2899a89b23bead8483c` 的“共用/火车里面/图”。左栏取自设计合图，中栏来自 [ebc9e605 的实拍](../shore)，右栏为本次实拍。同一节的前后实拍共用 poses.json 和游戏内时间，分辨率 1920 × 1200。白车在眠风环线近岸，绿车在湖西侧。

[白车餐车和套房](ceiling.jpg) · [榻榻米与车头](tatami.jpg) · [绿车观景台、酒廊和餐厅](salon.jpg) · [绿车套房与车尾](suite.jpg)

![白车餐车和套房](ceiling.jpg)
![榻榻米与车头](tatami.jpg)
![绿车前段](salon.jpg)
![绿车后段](suite.jpg)

保留源模型和花房拱架。在近景沿导入模型的位置细分 495 根浅木顶条，分开顶衬与顶条，降低木纹对比，修正阅读角暗带及漆面，区分日光、灯罩与入夜后的室内反光。绿车两间套房共用参考图，车尾设计图视角更远。实际地貌、窗外天空、光斑、床品、贯通口与设计图仍有差别。十张对照按 320 × 200 的 HSV 均值比较，亮度相对偏差最大 7.5%，饱和度最大 8.6%。此数值不能验证局部光影、构图或动态稳定性。

## 地图同步记录

铁路中心线、道路平面位置和桥端坐标保留。请在后续重烘道路时保留这四处净空修正。坐标为地图平面米。

位置 | 问题与处理
---|---
[路 130](130.jpg) (12849.33, 8682.96) | 抬桥时边缘下部仍固定在旧岸高，侧面穿进包间。让底边与弯道肩部跟随桥面。
[路 14](14.jpg) (20180, 7664) | 救援步桥下坡太早。跨过轨道后分两段下楼，中间留平台。
[路 138](138.jpg) (9867.38, 5084.05) | 删除与斜向轨道冲突的中墩，改为浅梁跨越，跨中抬约 0.29 米。
[L8](L8.jpg) (23456.8, 14232.9) | 平交铺装按轨面纵坡顺接，在两侧渐变回原路面。

路 130 复现取实际轨枕位置作为独立测试段。此前挡住车内的几何体在同机位及后续 9 米的十帧未再出现。该段仅供排查，不增加运营线路。

![桥下同机位](bridge.jpg)
[每隔 0.9 米的十帧](travel.jpg)

## 复查

从仓库根目录，用 Godot 4.6.3 和已导入资源的 game 工程复拍。Python 净空检查需要 NumPy 和 SciPy。每个拍摄脚本使用独立的临时输出目录。

```powershell
python tools/country/check_rail_paving.py
python tools/country/check_bridge_wire.py
python tools/country/check_quality.py game
godot --headless --path game --script res://terrain/sleeper/check_ride.gd
foreach ($name in 'capture','crossing','travel') {
    $env:CAFE_OUT = (New-Item -ItemType Directory -Path (Join-Path $env:TEMP ([guid]::NewGuid().ToString()))).FullName
    $script = (Resolve-Path "docs/design/godot3d/integration/cabin/$name.gd").Path
    godot --path game --rendering-method forward_plus --rendering-driver vulkan --disable-vsync --resolution 640x400 --script $script -- --sakura-stop --quality=best
    Write-Output $env:CAFE_OUT
}
```

- 车内步行通过 10 节，行驶两段各约 74 米。沿线另看 0、18、37、56、74 米共 50 张，最后一个位置切换时段。
- 道路与桥梁抽查范围按 151,040 个轨枕位置计算，取宽 3.66 米、轨面以上 0.33 至 4.35 米的截面。读取 1,637,091 个候选三角面，命中从 17 个截面降至 0。六处桥下接触线中心至梁底最小间距约 0.29 米。该检查未覆盖植被、站台道具和所有动态姿态。
- 本次检查为工程内运行。既有叶片、花和服装 PNG 文件直接读取警告仍在，未验证导出包。
