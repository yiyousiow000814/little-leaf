# 雪笠村 · 雪落到什么地方

依据 [#740 的雪厚表](https://github.com/yiyousiow000814/little-leaf/blob/f26bba94/docs/design/world/codex/雪笠村/说明.md) 和游戏中的实物。此处只处理围栏、柴堆、长椅、灯顶和树，保留房子、树干、灯柱位置与原有碰撞。屋檐投影由现有草顶三角面取得。

## 连续世界实拍

在原游戏高画质下拍摄，1600 × 900。点开各图可查看原尺寸。

| 场景 | 近景 | 检查内容 |
|---|---|---|
| [从村子上方看](winter.jpg) | [路旁树池](walk.jpg) | 冬树随原位置和尺寸落位 |
| [围栏和雪见台](fence.jpg) | [长椅](seat.jpg) | 顶部长条顺栏杆起伏，靠背与椅座分别收边 |
| [柴堆](wood.jpg) | [木架吊灯](lantern.jpg) | 沿每根顶木收边，灯下不挂雪 |
| [杉树](pine.jpg) | [路灯](lamp.jpg) | 一层层覆盖，低枝避开 13275 号灯罩 |
| [村外渐变](fade.jpg) | [粗枝](limbs.jpg) | 村界以外 150 米渐退，细枝不覆雪 |

## 雪帽

[各段坐标与厚度](caps.csv)使用米。露天段有 640 块，中央名义厚度为 0.089 至 0.115 米，沿边缘逐渐变薄。座板、背板、顶木或栏杆伸到檐下时，按宽度方向三条线每约 4 厘米测一次天光，只在三条线都露天的部分铺雪。短于 14.5 厘米的零头省略，避免悬空碎屑。[有遮挡的部分](shelter.csv)单列，最后一列是沿长度的露天采样比例。

| 物件 | 核对结果 |
|---|---|
| 16 段围栏 | 从原 308 根横杆上取下旧的 4.6 厘米厚方条，精确删去 3,696 个旧雪三角面，含一根跨两块网格的横杆。保留木材和柱脚。303 段露天。 |
| 50 处柴堆 | 用首尾年轮中心和原生成尺寸对齐每堆上层 6 根原木。300 根中有 280 段可覆雪。 |
| 23 张长椅 | 实测 16 张椅座、17 个靠背有足够露天范围，檐下留空。 |
| 24 盏灯 | 21 个街灯斜帽和 3 个吊灯横梁。首拍发现灯 13275 被杉树 (21823.9, 6128.3) 的低枝遮住，只将朝灯的低枝收回，原灯位不动。 |

## 树冠

村内 2,064 个树位沿用原有高度、冠幅和旋转。4 组冬态树各有 4 种姿态和 3 级远近细节。覆雪的粗枝和杉层在模型缩放之后按世界单位增加 0.10 至 0.18 米厚的雪，边缘和梢头减薄。枝与雪一起随现有风场轻摆。

村界采用 (21534, 5970) 至 (22266, 6660)。村外由树到该矩形的实际距离控制，积雪厚度和颜色渐退，同时逐步恢复常态树。边界相交的林地页复核了 7,185 组原始变换和颜色记录。落在村外 150 米范围内的 4,528 棵树中，2,356 棵保留厚薄不同的冬冠，2,172 棵使用常态树。150 米以外不换树。未更改其他地区的树种映射。

## 复测

见 [Godot 日志](run.txt) 和 [检测脚本](check.gd)。附 [拍摄脚本](views.gd) 供同角度复拍。长椅和柴堆以实际游戏几何定位，若重烘物件、围栏、屋顶或灯位，须重跑雪帽生成和核对。

固定相机各看 8 帧 PNG，按同一像素 RGB 三通道最大极差统计。木堆矩形 (592,404) 至 (1015,526) 的第 99 百分位为 7，峰值 52，5 个边缘像素超过 30。围栏 (403,473) 至 (590,578) 的第 99 百分位为 4，峰值 20。坐标从左上角起，右下不含，满量程 255。这些样本只覆盖固定机位，不能保证移动时远近切换或所有边缘完全无闪烁。

```powershell
$env:PYTHONPATH="tools/town;tools/country"
python tools/country/kasa_caps.py
python tools/country/kasa_boughs.py
godot --headless --path game --script ../docs/design/godot3d/homes/close48/caps/check.gd --quit-after 120
$env:CAFE_OUT=Join-Path $env:TEMP "LeafKasaViews"
New-Item -ItemType Directory -Force $env:CAFE_OUT
$env:CAPS_BURST="wood,fence"
$env:TARGETS=""
godot --path game --resolution 1600x900 --windowed --disable-vsync --fixed-fps 30 --rendering-method forward_plus --script ../docs/design/godot3d/homes/close48/caps/views.gd -- --quality=high
```
