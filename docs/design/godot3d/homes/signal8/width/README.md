# 三处既有信号灯位置和通行复核

依据 #740 的 `f8a58fa9`，核对「共用/红绿灯/三处用哪一款.json」与三地「地图/小物件.geojson」。87 个点的地点、坐标、朝向和款式一致，均为换旧灯。游戏保留前 61 个编号，新接入小叶镇 65 支、枫林城 19 支、灯河港 3 支，共 148 支。前一批实测见[五款报告](../../signal/width/README.md)。本次不改路形、房子或人行道。

## 请地图同步的六个位置

单位为米，坐标按地图 x、y 排列，对应游戏 x、z。朝向保持原值。[微调数据](suggest.csv)和[实测对照](checks.csv)可按 id 联查，其余 81 处沿用原坐标。

|游戏编号|原位置|落地位置|原因|
|---|---|---|---|
|105 小叶镇|8438.95, 7087.01|8438.942, 7087.435|净宽从 1.198 增至 1.623|
|119 小叶镇|8497.64, 7399.61|8497.592, 7399.778|净宽从 1.355 增至 1.529|
|142 枫林城|24761.59, 6614.90|24761.548, 6614.809|离实铺提示砖 8.4 厘米|
|143 枫林城|24959.23, 7045.05|24959.83, 7045.05|旧灯笼 11628 在 (24959.17, 7045.65) 遮住灯面。沿街错开 60 厘米，横向间隔从 6 增至 66 厘米|
|145 枫林城|24940.89, 7036.06|24940.885, 7035.96|离实铺提示砖 8.2 厘米|
|148 灯河港|23753.50, 13285.40|23753.356, 13285.441|离实铺提示砖 9.0 厘米|

[横断面核查](audit.py)在地面上方 2.1 米内取实物模型及按钮的投影凸包，计入图纸中的树、座椅、围栏和建筑等障碍，并核对实际铺面与标记。表中 plan、paved 分别为图纸和铺面可用侧宽，clear 取较小值。guide、strip 分别是图纸盲道和实铺提示砖距离。road 是灯柱中心到行车面边缘的距离，required 为该款伸出量。87 处 clear 均不小于 1.5 米，最低 1.52923 米，road 均大于 required。124 号距实铺提示砖仅 5.45 毫米，后续若铺面重烘应复核。以上是所测横断面，未遍历步行轨迹，未评估所有行车方向的视野。

[底座核查](feet.csv)使用游戏加载的近远模型底部顶点与地砖三角面逐点插值，2,534 个样本均落在人行道，最小嵌入 30.18 毫米。站前街铺面按独立街道模型坐标读取。

## 共用交通网格

[旧灯对应](phase.csv)保留原 141 支灯面中心和亮色供相位核对。按源灯位、灯头高度和杆身尺寸定位，68、132 号跨网格分块。清除三地 9,582 个旧三角面，停用站前街原四个发光面。先应用路灯变更，再移除旧信号灯，因此 7 个批次的面号取决于路灯样式。灯河港 1370958 中四盏路灯先移除 1,032 个面，旧信号灯 146、147 要相应提前。小叶镇 3 个批次有路灯分处信号灯前后，不能直接用总面数之差。按[实测偏移](variants.csv)匹配两种已知长度，未识别长度仍报错。默认和基准下 9,582 个待删三角的全部坐标逐一相同。

在 Godot 4.6.3 无画面模式下分别运行正式、路灯预览、路灯基准，三次均覆盖 44 个批次、211 支旧杆、14,240 个三角面，移除范围外的顶点、法线和颜色不变。非空网格逐点对照脚下碰撞，最大偏差 0.05341 毫米。最终 signal_moves.json 的 SHA-256 为 `c127b37959025b3ca6f8c03362e3b2361849d60dcf4e1541a903a6bf0aa4449d`。

## 复跑

在仓库根目录执行，先将 $god 设为 Godot 4.6.3 控制台路径。需要本地 #740 提交、Python、NumPy、SciPy 和 Shapely 2。下列核查会重写本目录的报告表格。仅在要重生成游戏表时，另执行 `python -B tools/country/signal8_moves.py $a`，该命令保留前 61 点。

```powershell
$env:PYTHONPATH = "tools/country;tools/town;tools/wheat;tools/shell;$env:PYTHONPATH"
$d = (Resolve-Path docs/design/godot3d/homes/signal8/width).Path
$tmp = Join-Path $env:TEMP ("leaf-signals-" + [guid]::NewGuid())
$a = (New-Item -ItemType Directory -Path "$tmp/default" -Force).FullName
$b = (New-Item -ItemType Directory -Path "$tmp/baseline" -Force).FullName
& $god --headless --path game --script "$d/survey.gd" -- $a
& $god --headless --path game --script "$d/survey.gd" -- $b --lamp-baseline
& $god --headless --path game --script (Resolve-Path "$d/../../round27/strip/paving.gd").Path -- $a
python -B "$d/variants.py" $a $b
python -B "$d/feet.py" $a
python -B "$d/audit.py" $a
& $god --headless --path game --script "$d/check.gd"
& $god --headless --path game --script "$d/check.gd" -- --lamp-star-preview
& $god --headless --path game --script "$d/check.gd" -- --lamp-baseline
```
