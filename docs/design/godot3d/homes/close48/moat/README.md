# 白鹤城护城河与鹿鸣原复核

依据 [#740 的地图回答](https://github.com/yiyousiow000814/little-leaf/blob/f26bba94/docs/design/world/codex/地图回答.md)、白鹤城地图说明和鹿影塔第二版。沿用[塔体与室内旧证据](../../antler/README.md)和[门楼落脚台](../../watergate/README.md)，本轮查连续世界。地图坐标为 X、Z，单位米。

## 白鹤城

- [13 段水位](pools.csv)的 1,938 个地图样点与全图一致。外圈 3.0 至 17.1 米，内圈 15.9 至 20.8 米。原单城的各段是平的，连续世界却把石坎两侧 6 米格的水位连成斜面。
- 在原网格上沿[石坎](sills.csv)切开跨坎的 174 个三角面，替换七页的水网，沿用相同材质、岸线和剔除规则。没有修改全图高度、全图水位或增加第二层水。原坎顶比高水面高 33.4 厘米，每道中央降低 3 至 4 块压石和其下石芯的上缘，在高水面以下 5 厘米形成[溢流口](outlets.csv)，水朝低池落下。两端位置和高度保留。
- 重新读取打包文件，七页共 14,658 个三角面。每页投影的并集和各面面积总和都等于 192 × 192 平方米。首测有一处 0.00293 平方米的细缝，已将对角切点的两轴统一到当地浮点坐标的较粗步长，复测无空洞、无重叠。[离石坎两侧各 45 厘米处的 1,326 次取样](verify.csv)按游戏线性插值还原，最大水位差 0.0000061 米。
- 南门从 (25681.6, 12055.0) 沿登城道过桥，至 (25684.8, 12020.9) 折返，共 584 步、68.71 米。两条桥线已有连续的同层桥面，保留交会处 20 米和接北岸时道路高度表的 19.8 米。试走从桥面的实际碰撞发起，不测试地图瞬移落点。

## 鹿鸣原

- 旧石灯 84 座保留，按新版点表核对沿路 54 盏矮灯，矮灯底座距旧灯最近 4.089 米。保留 (26732.56, 9239.33) 被碰歪的灯头。原单城展示有灯光，连续世界缺少向下照明。本轮用相同灯位与参数接入，灯光数量随画质调整，无额外灯杆、藏灯或声音。
- 336 号鹿影塔中心 (26320, 9236)，高 33.38 米。六圈中线平距 303.42 米，按测绘折线算最高坡度 9.16%，原模型 2,592 个采样点最小净高 2.793 米，踏面误差最大 1.15 厘米。保留终点护栏，在图示入口约 85° 处转入平台。从坡脚到平台并原路返回共 5,634 步、611.35 米，包括转入平台的距离。
- 在 23 时逐盏定位步道灯和塔灯，90 个向下灯位全部命中，测试配置周转使用 12 个光源。中午熄灭，离区释放。

## 复现

[Godot 4.6.3 无画面检测输出](verification.txt)。验证了网格、灯的方向和开关、连续步行。没有以此代替显卡动态画面、闪烁或帧率验收。

使用现有地图烘焙环境和独立的游戏测试配置。在仓库根目录运行，`MOAT_TEST` 指向独立临时目录。`moat48.py` 从本地所存 #740 提取对照文件，重建本区补丁和表格。重烘白鹤城院墙时须同时重建此补丁，局部修正使用原始数据块偏移。

```powershell
$env:PYTHONPATH="tools/town;tools/wheat;tools/shell;tools/country"
$env:MOAT_TEST=Join-Path $env:TEMP "LeafMoat48"
python tools/country/moat48.py $env:MOAT_TEST
python tools/town/check_deertower.py "$env:MOAT_TEST/鹿鸣原"
python tools/town/check_replant_water.py $env:MOAT_TEST
python tools/country/check_quality.py game
godot --headless --path game --script ../tools/country/moat48_test.gd --quit-after 1500
```

`moat48.bin` SHA-256 `717fc76f16841372d2e6b25ced7107007347c967d2b11d0af3fc432146aaef70`

## 连续世界实拍

Godot 4.6.3，Forward+，RTX 3090，1600 × 900，高画质。[九处现场和桥面复拍的加载记录](render.txt)。各张均取自实际场景，未对图片补绘。

|地点|全貌|细部|另一个角度|
|---|---|---|---|
|白鹤城南段石坎|[下游](downstream.jpg)|[溢流口](spill.jpg)|[上游](upstream.jpg)|
|白鹤城南门|[桥面交会](gate.jpg)|[步行视角](walk.jpg)|[收拢板缝前](gap.jpg)|
|鹿鸣原|[鹿影塔](tower.jpg)|[坡道亮灯](ramp.jpg)|[顶层](deck.jpg)|

[傍晚的矮灯步道](lamps.jpg)使用原有灯具，五个原纸罩数据块随向下灯光同步亮起。石坎水帘的纵向水纹分成不同长度、不同流速，在落水处略向两侧铺开。

南门两跨交会时，侧板穿出桥面形成一道横线。已将交会处 13 对侧板三角面的上缘收回桥面下方，保留露在外侧的部分。其后近看还有亮白细缝，源自桥板每侧预留约 3 毫米的间隙。按原底层每段两侧的端点等分，55 组共 275 块面板共用边线，板色、行走面和栏杆不变。

对三处固定镜头各连拍 8 帧 PNG，按每像素 RGB 三通道中最大的帧间极差检查。[收缝前](before.csv)与[同角度复测](frames.csv)相比，桥面中心取样框峰值由 50 降至 1，左下由 51 降至 5，两框第 99 百分位均为 1（满量程 255）。石坎左侧和鹿影塔坡道取样框的第 99 百分位分别为 5 和 2。这是固定机位的短时抽查，水流、远景和移动镜头的全部闪烁仍不能据此排除。

[拍摄脚本](views.gd)和[逐帧统计](frames.py)在仓库根目录运行。第二轮只重拍 gate、walk，可设 TARGETS 取子集。统计需要 Pillow 和 NumPy。

```powershell
$env:CAFE_OUT=Join-Path $env:TEMP "LeafMoatViews"
New-Item -ItemType Directory -Force $env:CAFE_OUT
$env:MOAT_BURST="spill,walk,ramp"
$env:TARGETS=""
godot --path game --resolution 1600x900 --windowed --disable-vsync --fixed-fps 30 --rendering-method forward_plus --script ../docs/design/godot3d/homes/close48/moat/views.gd -- --quality=high
python docs/design/godot3d/homes/close48/moat/frames.py $env:CAFE_OUT
```
