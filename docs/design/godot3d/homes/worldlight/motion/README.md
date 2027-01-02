# 大世界近墙移动复查

## 斜墙上会动的暗纹

星川的墙只露出一大片平面，镜头横移几厘米就有明暗波纹。麦丘风车的斜面也出现密纹。只调整相机近远裁剪、开启级联过渡或局部重置模型原点，在这两个位置都未消除问题。阴影深度偏移由气候脚本设成 0.032，原来世界层法线偏移为 0.66。现在世界层将太阳与月亮的深度偏移设为 0.16，Forward+ 法线偏移为 1.15，兼容渲染用引擎原生的 2.0。相机、阴影距离、滤波、材质及场景几何均保持不变。

Godot 4.6.3，RTX 3090，800×500，视角 72°，近裁面 0.047 m。同一场景依次套用原值和改后值，各沿 (2,0,1) 方向移动约 5.24 cm，共 13 帧，取第 7 帧原图。城镇分片在同组样本内没有替换。九组机位、时间组合，两种渲染器合计 468 帧。

下面的数值是同一像素连续三帧先变亮再变暗或相反、前后两次均变化至少 6 个灰阶的累计次数。风车取 x∈[56,170)、y∈[47,415)，星川取 x∈[50,430)、y∈[20,450)。这是短距离微动测试，门边、凸棱和投影边缘仍会计入。

| 墙面 | Forward+ 前 → 后 | 兼容渲染 前 → 后 |
|---|---:|---:|
| 麦丘风车 14 时 | 77,811 → 1,109 | 98,420 → 4,407 |
| 麦丘风车 16.8 时 | 539 → 131 | 526 → 19 |
| 星川 14 时 | 68,672 → 0 | 148,486 → 0 |
| 星川 2 时 | 0 → 0 | 12 → 0 |

| 原图 | 改前 | 改后 |
|---|---|---|
| 麦丘风车 | ![](forward_plus-mill-before.png) | ![](forward_plus-mill-after.png) |
| 星川 | ![](forward_plus-star-before.png) | ![](forward_plus-star-after.png) |
| 麦丘风车 · 兼容 | ![](gl_compatibility-mill-before.png) | ![](gl_compatibility-mill-after.png) |
| 星川 · 兼容 | ![](gl_compatibility-star-before.png) | ![](gl_compatibility-star-after.png) |

风车右侧草地阴影轮廓保留。第 7 帧 [470,790) × [300,450) 窗口内，绿通道低于 160 的区域改前改后交并比为 99.2% 和 98.3%。[Forward+ 林地](forward_plus-forest-after.png) 和 [兼容渲染林地](gl_compatibility-forest-after.png) 可核对树脚与投影。六个分区各选一格建筑，在 160 m / 205 m 两个阈值两侧往返，每格切换 5 次。已加载后逐帧核查，未出现同格远近模型双挂或同时缺失。

[Forward+ 数据](forward_plus.csv) · [兼容渲染数据](gl_compatibility.csv)。全帧统计还包括风动、植被、窗框、远景及正常的视差，部分高阈值计数仍会上升，例如兼容渲染的枫林城。这里只验证两处近墙暗纹和抽检分片的切换，不涵盖其他共面、穿插和所有室内灯。

## 复测

从仓库根目录运行，需可用显卡及 Python NumPy。每次指定独立的空目录，临时灰度数据约 94 MB。

```powershell
foreach ($mode in @('forward_plus','gl_compatibility')) {
    $env:MOTION_OUT = Join-Path $env:TEMP ("LLMotion-" + $mode + "-" + [guid]::NewGuid())
    godot --rendering-method $mode --path game --resolution 800x500 --script (Resolve-Path tools/country/worldlight_motion.gd).Path
    python tools/country/worldlight_motion.py $env:MOTION_OUT
    Get-Content "$env:MOTION_OUT/motion.csv"
}
godot --headless --path game --script (Resolve-Path tools/country/worldlight_motion_lod.gd).Path
```
