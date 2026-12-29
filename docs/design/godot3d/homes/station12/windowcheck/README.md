# 水果铺 17452 · 夜间橱窗与货架

[站前街](../README.md) · [昼间陈列](../produce/South.md) · [九个夜间机位静止与微移数据](night.csv)

20 时，店外以可行走路面、店内以首层地板为基准，视点高 1.70 米。两轮都在全图中确认外墙和室内均已加载。补拍 14 时同机位识别玻璃发光与实物遮挡的区别。

| 调整前 | 调整后 |
| --- | --- |
| ![近看橙色横带和门玻璃色块](before-glassB.jpg) | ![橱窗和门玻璃恢复通透](glassB.jpg) |
| ![6.9 米外上下分色](before-straight.jpg) | ![同机位整面柔光](straight.jpg) |

原来的发光按空间网格分区，正好在橱窗中间横切。调整后近看可辨灯具、柜台和货架，远景仍保留整面暖光。第一轮去掉色块后，6.9 米正面的窗棂边还有反复跳动，微移 20 个重复像素中 16 个在图像 x=1000，y=463–478，静止 20 个中 18 个在 x=1004，y=394–411。第二轮降低远处的亮度，让下缘自然暗下来。[第二轮同机位](refined.csv)正面微移与静止均为 0，近处 glassB 微移 2 → 0。画面采用第二轮结果。门把手视角静止仍有 7 个重复像素，转轴侧微移 7 个，室内远架静止和微移各 3 个。不能据此认定闪烁已全部消除。

| 门后看把手与货架 | 门边货架和木箱 |
| --- | --- |
| ![开门后仍见地砖间隙](handle.jpg) | ![八格货架](rack.jpg) |

[内侧货架](far.jpg) · [柜台向外](desk.jpg)。实拍开门位置能看到门背和货架之间的空隙，未见门把手插入商品。未测整个开门行程的最小净距。

## 复拍

Godot 4.6.3，Forward+，RTX 3090。每机位夜景各采六帧静止与六帧横移，横移每步 0.75 毫米。亮度相邻两次变化反向且均超过 12 计一次反跳，累计至少两次的像素另计。表内含反射、边缘和动态物件。

```powershell
$env:CAFE_OUT = "$env:TEMP/fruit-night"
godot --path game --resolution 1600x900 --fixed-fps 30 --disable-vsync --rendering-method forward_plus --script ../tools/country/station_window_check.gd -- --quality=high
```

两轮分别保留在独立文件夹，使用 `tools/country/check_wall_motion.py` 对两个输出目录做相同统计。
