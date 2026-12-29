# 雪山村庄南坡 · 桥墩下的融雪带

按 [#740 的 995fb006 检查单](https://github.com/yiyousiow000814/little-leaf/blob/995fb006/docs/design/world/codex/检查/2026-12-29.md) 第一组第 3 项复核。运行场景为 `res://terrain/world.tscn`，现有地形底图标识 `7aa07995`。没有改桥、树根坐标、村庄边界或高度图，不需要地图侧回写。

## 桥下 (11352, 3924)

| 改前 | 改后 |
| --- | --- |
| ![桥墩处原来一侧白树、一侧绿树](crossing-before.jpg) | ![同高的桥下草地已连起来](crossing.jpg) |
| ![从山脚望向村庄](rise-before.jpg) | ![草地经过薄雪上接山脊](rise.jpg) |
| ![原来林中低海拔也整片白树](woods-before.jpg) | ![林间低处露绿，坡上树冠留雪](woods.jpg) |

[反向看南坡](ridge.jpg) · [地面剖面 751 个样本](transect.csv)

同机位 Godot 实拍。复核期间世界日照、雾和树冠模型也在同步调整，前后图能比较植被及雪地分布，不宜单独比较亮度。

## 验证

沿 x = 11352，自北向南每米读取游戏已加载地面高度，包含近景地形修正。基础积雪权重从 95% 降到 5% 的水平距离约 **323 米**，超过 200 米的目标。这个数值表示沿指定剖面的融雪过渡宽度，并非像素白色占比。横坡、岩壁和积雪斑块会有局部差异。

| 地图纵坐标 | 地面米数 | 基础积雪权重 |
| ---: | ---: | ---: |
| 3710 | 217.765 | 95.2% |
| 3750 | 196.890 | 78.6% |
| 3800 | 174.570 | 53.4% |
| 3850 | 157.915 | 32.9% |
| 3924 | 144.105 | 16.4% |
| 4033 | 132.753 | 4.9% |

桥两侧都按实际海拔渐变。地面额外参考坡面朝向和多尺度积雪斑块，岩面保留裸露处。树冠读取树根处高度，朝上枝叶留雪较久。近景草尖逐渐变淡、变短。高处保留原有冬树，低处改用同一树种的常态枝叶。局部着色范围向四周淡出，避免在地图分块处切断。

## 重拍

仓库根目录运行，Godot 4.6.3 Forward+，1440 × 900。脚本保存原始游戏截图和剖面，不要求写入仓库。

```powershell
$env:CAFE_OUT = Join-Path $env:TEMP LittleLeafSnowline
New-Item -ItemType Directory -Force -Path $env:CAFE_OUT
godot --path game --rendering-method forward_plus --rendering-driver vulkan --resolution 1440x900 --script "$PWD/tools/country/snowline.gd"
```
